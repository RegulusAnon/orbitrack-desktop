"""SQLite-backed cache of satellites, element sets and groups.

The database is a single file in ``DATA_DIR`` so it survives container
restarts (mount a volume) and the app keeps working offline with the last
downloaded elements.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .orbit.catalog import KNOWN_GROUPS_BY_ID, guess_operator
from .orbit.elements import OMM

SCHEMA = """
CREATE TABLE IF NOT EXISTS satellites (
    norad_id     INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    object_id    TEXT,
    epoch        TEXT NOT NULL,
    omm          TEXT NOT NULL,
    operator     TEXT,
    country      TEXT,
    object_type  TEXT,
    launch_date  TEXT,
    source       TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sat_name ON satellites(name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_sat_operator ON satellites(operator);

CREATE TABLE IF NOT EXISTS groups (
    id          TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    category    TEXT NOT NULL,
    kind        TEXT NOT NULL,          -- celestrak | custom | demo
    auto_refresh INTEGER NOT NULL DEFAULT 0,
    last_fetch  TEXT,
    last_error  TEXT
);

CREATE TABLE IF NOT EXISTS group_members (
    group_id  TEXT NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
    norad_id  INTEGER NOT NULL REFERENCES satellites(norad_id) ON DELETE CASCADE,
    PRIMARY KEY (group_id, norad_id)
);
CREATE INDEX IF NOT EXISTS idx_members_sat ON group_members(norad_id);
"""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def _should_replace(existing: sqlite3.Row | None, new_epoch: str, new_source: str) -> bool:
    """Decide whether an incoming element set replaces the stored one."""
    if existing is None or new_source == "custom":
        return True
    if existing["source"] == "demo":
        return True
    if new_source == "demo":
        return False
    return new_epoch >= existing["epoch"]


@dataclass
class SearchResult:
    total: int
    items: list[dict]


class Store:
    """Thread-safe repository over a SQLite database."""

    def __init__(self, path: Path | str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        if self.path != ":memory:":
            self._conn.execute("PRAGMA journal_mode = WAL")
        self._conn.executescript(SCHEMA)

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    @contextmanager
    def _tx(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            try:
                yield self._conn
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    # ------------------------------------------------------------------ groups

    def ensure_group(
        self,
        group_id: str,
        kind: str,
        label: str | None = None,
        category: str | None = None,
        auto_refresh: bool = False,
    ) -> None:
        known = KNOWN_GROUPS_BY_ID.get(group_id)
        label = label or (known.label if known else group_id)
        category = category or (known.category if known else ("Custom" if kind == "custom" else "Other"))
        with self._tx() as db:
            db.execute(
                """INSERT INTO groups(id, label, category, kind, auto_refresh)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                     auto_refresh = MAX(groups.auto_refresh, excluded.auto_refresh)""",
                (group_id, label, category, kind, int(auto_refresh)),
            )

    def list_groups(self) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                """SELECT g.*, COUNT(m.norad_id) AS count
                   FROM groups g LEFT JOIN group_members m ON m.group_id = g.id
                   GROUP BY g.id ORDER BY g.category, g.label"""
            ).fetchall()
        return [dict(r) | {"auto_refresh": bool(r["auto_refresh"])} for r in rows]

    def get_group(self, group_id: str) -> dict | None:
        return next((g for g in self.list_groups() if g["id"] == group_id), None)

    def mark_group_fetch(self, group_id: str, error: str | None = None) -> None:
        with self._tx() as db:
            if error:
                db.execute("UPDATE groups SET last_error = ? WHERE id = ?", (error[:500], group_id))
            else:
                db.execute(
                    "UPDATE groups SET last_fetch = ?, last_error = NULL WHERE id = ?",
                    (_now(), group_id),
                )

    def delete_group(self, group_id: str) -> bool:
        with self._tx() as db:
            cur = db.execute("DELETE FROM groups WHERE id = ?", (group_id,))
            deleted = cur.rowcount > 0
        self.prune_orphans()
        return deleted

    # -------------------------------------------------------------- satellites

    def upsert_elements(
        self,
        records: Iterable[OMM],
        group_id: str,
        source: str,
        replace_group: bool = False,
    ) -> int:
        """Insert or update element sets and add them to ``group_id``.

        Conflict rules for an existing NORAD ID:

        * demo data is always replaced by real data;
        * an explicit user upload (``source='custom'``) always wins;
        * otherwise the element set with the newest epoch wins.
        """
        records = list(records)
        now = _now()
        with self._tx() as db:
            if replace_group:
                db.execute("DELETE FROM group_members WHERE group_id = ?", (group_id,))
            for rec in records:
                norad = rec["NORAD_CAT_ID"]
                existing = db.execute("SELECT epoch, source FROM satellites WHERE norad_id = ?", (norad,)).fetchone()
                if _should_replace(existing, rec["EPOCH"], source):
                    operator, country = guess_operator(rec["OBJECT_NAME"])
                    db.execute(
                        """INSERT INTO satellites(norad_id, name, object_id, epoch, omm, operator,
                                                  country, source, updated_at)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                           ON CONFLICT(norad_id) DO UPDATE SET
                             name = excluded.name,
                             object_id = excluded.object_id,
                             epoch = excluded.epoch,
                             omm = excluded.omm,
                             operator = COALESCE(satellites.operator, excluded.operator),
                             country = COALESCE(satellites.country, excluded.country),
                             source = excluded.source,
                             updated_at = excluded.updated_at""",
                        (
                            norad,
                            rec["OBJECT_NAME"],
                            rec.get("OBJECT_ID"),
                            rec["EPOCH"],
                            json.dumps(rec, separators=(",", ":")),
                            operator,
                            country,
                            source,
                            now,
                        ),
                    )
                db.execute(
                    "INSERT OR IGNORE INTO group_members(group_id, norad_id) VALUES (?, ?)",
                    (group_id, norad),
                )
        if replace_group:
            self.prune_orphans()
        return len(records)

    def update_metadata(self, rows: Iterable[dict]) -> int:
        """Apply SATCAT metadata (operator/country/type/launch date)."""
        count = 0
        with self._tx() as db:
            for row in rows:
                cur = db.execute(
                    """UPDATE satellites SET
                         country = COALESCE(?, country),
                         object_type = COALESCE(?, object_type),
                         launch_date = COALESCE(?, launch_date)
                       WHERE norad_id = ?""",
                    (row.get("country"), row.get("object_type"), row.get("launch_date"), row["norad_id"]),
                )
                count += cur.rowcount
        return count

    def prune_orphans(self) -> int:
        with self._tx() as db:
            cur = db.execute("DELETE FROM satellites WHERE norad_id NOT IN (SELECT norad_id FROM group_members)")
            return cur.rowcount

    def count(self) -> int:
        with self._lock:
            return self._conn.execute("SELECT COUNT(*) FROM satellites").fetchone()[0]

    def _row_to_summary(self, row: sqlite3.Row, groups: list[str]) -> dict:
        return {
            "norad_id": row["norad_id"],
            "name": row["name"],
            "object_id": row["object_id"],
            "epoch": row["epoch"],
            "operator": row["operator"],
            "country": row["country"],
            "object_type": row["object_type"],
            "launch_date": row["launch_date"],
            "source": row["source"],
            "groups": groups,
        }

    def _groups_for(self, ids: list[int]) -> dict[int, list[str]]:
        out: dict[int, list[str]] = {i: [] for i in ids}
        if not ids:
            return out
        with self._lock:
            for chunk_start in range(0, len(ids), 900):
                chunk = ids[chunk_start : chunk_start + 900]
                q = ",".join("?" * len(chunk))
                for r in self._conn.execute(
                    f"SELECT norad_id, group_id FROM group_members WHERE norad_id IN ({q}) ORDER BY group_id",
                    chunk,
                ):
                    out[r["norad_id"]].append(r["group_id"])
        return out

    def _where(
        self,
        q: str | None,
        groups: list[str] | None,
        operator: str | None,
        norad_ids: list[int] | None = None,
    ) -> tuple[str, list]:
        clauses: list[str] = []
        params: list = []
        if q:
            term = q.strip()
            if term.isdigit():
                clauses.append("(s.norad_id = ? OR s.name LIKE ? COLLATE NOCASE)")
                params += [int(term), f"%{term}%"]
            else:
                clauses.append(
                    "(s.name LIKE ? COLLATE NOCASE OR s.object_id LIKE ? COLLATE NOCASE "
                    "OR s.operator LIKE ? COLLATE NOCASE)"
                )
                params += [f"%{term}%"] * 3
        if groups:
            marks = ",".join("?" * len(groups))
            clauses.append(f"s.norad_id IN (SELECT norad_id FROM group_members WHERE group_id IN ({marks}))")
            params += groups
        if operator:
            clauses.append("s.operator LIKE ? COLLATE NOCASE")
            params.append(f"%{operator}%")
        if norad_ids:
            marks = ",".join("?" * len(norad_ids))
            clauses.append(f"s.norad_id IN ({marks})")
            params += norad_ids
        return (" WHERE " + " AND ".join(clauses)) if clauses else "", params

    def search(
        self,
        q: str | None = None,
        groups: list[str] | None = None,
        operator: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> SearchResult:
        where, params = self._where(q, groups, operator)
        with self._lock:
            total = self._conn.execute(f"SELECT COUNT(*) FROM satellites s{where}", params).fetchone()[0]
            rows = self._conn.execute(
                f"SELECT s.* FROM satellites s{where} ORDER BY s.name COLLATE NOCASE LIMIT ? OFFSET ?",
                params + [limit, offset],
            ).fetchall()
        groups_map = self._groups_for([r["norad_id"] for r in rows])
        return SearchResult(total, [self._row_to_summary(r, groups_map[r["norad_id"]]) for r in rows])

    def elements(
        self,
        q: str | None = None,
        groups: list[str] | None = None,
        operator: str | None = None,
        norad_ids: list[int] | None = None,
        limit: int | None = None,
    ) -> list[dict]:
        """Satellites with their full OMM, for client-side propagation."""
        where, params = self._where(q, groups, operator, norad_ids)
        sql = f"SELECT s.* FROM satellites s{where} ORDER BY s.norad_id"
        if limit:
            sql += " LIMIT ?"
            params = params + [limit]
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        groups_map = self._groups_for([r["norad_id"] for r in rows])
        return [self._row_to_summary(r, groups_map[r["norad_id"]]) | {"omm": json.loads(r["omm"])} for r in rows]

    def get(self, norad_id: int) -> dict | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM satellites WHERE norad_id = ?", (norad_id,)).fetchone()
        if row is None:
            return None
        groups = self._groups_for([norad_id])[norad_id]
        return self._row_to_summary(row, groups) | {"omm": json.loads(row["omm"])}

    def operators(self) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                """SELECT operator, COUNT(*) AS count FROM satellites
                   WHERE operator IS NOT NULL GROUP BY operator ORDER BY count DESC"""
            ).fetchall()
        return [dict(r) for r in rows]
