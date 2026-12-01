"""Periodic refresh of element sets from CelesTrak, plus the demo catalog."""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta
from importlib import resources

from .config import Settings
from .orbit.catalog import KNOWN_GROUPS_BY_ID
from .orbit.elements import normalize_omm
from .sources.celestrak import CelestrakClient, CelestrakError
from .store import Store

log = logging.getLogger(__name__)

#: CelesTrak asks clients not to re-download the same data within 2 hours.
MIN_REFRESH_INTERVAL = timedelta(hours=2)


def load_demo_catalog(store: Store) -> int:
    """Load the bundled demonstration catalog into the ``demo`` group."""
    raw = resources.files("orbitrack_core.data").joinpath("demo_catalog.json").read_text("utf-8")
    payload = json.loads(raw)
    by_group: dict[str, list] = {}
    for item in payload["satellites"]:
        groups = item.get("groups") or ["demo"]
        record = normalize_omm({k: v for k, v in item.items() if k != "groups"})
        for group in groups:
            by_group.setdefault(group, []).append(record)
    # Demo satellites go into the same groups as real CelesTrak data, so the
    # first successful refresh of a group transparently replaces them.
    for group, records in by_group.items():
        kind = "celestrak" if group in KNOWN_GROUPS_BY_ID else "demo"
        store.ensure_group(group, kind=kind)
        store.upsert_elements(records, group, source="demo")
    n = store.count()
    log.info("Loaded %d demo satellites", n)
    return n


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class RefreshTooSoon(Exception):
    def __init__(self, retry_after: timedelta):
        super().__init__(f"Group refreshed recently; retry in {int(retry_after.total_seconds())} s")
        self.retry_after = retry_after


class Updater:
    """Downloads CelesTrak groups and keeps them fresh."""

    def __init__(self, settings: Settings, store: Store, client: CelestrakClient | None = None):
        self.settings = settings
        self.store = store
        self.client = client or CelestrakClient(
            settings.celestrak_base_url,
            timeout=settings.http_timeout_seconds,
            user_agent=settings.user_agent,
        )
        self._lock = asyncio.Lock()
        self._task: asyncio.Task | None = None
        self.last_cycle: datetime | None = None

    # ----------------------------------------------------------------- setup

    def bootstrap(self) -> None:
        """Register configured groups and seed demo data if the cache is empty."""
        for group in self.settings.celestrak_groups:
            self.store.ensure_group(group, kind="celestrak", auto_refresh=True)
        if self.settings.preload_demo and self.store.count() == 0:
            load_demo_catalog(self.store)

    # --------------------------------------------------------------- refresh

    def _is_stale(self, group: dict) -> bool:
        last = _parse_ts(group.get("last_fetch"))
        if last is None:
            return True
        age = datetime.now(UTC) - last
        return age >= timedelta(hours=self.settings.tle_refresh_hours)

    async def refresh_group(self, group_id: str, *, force: bool = False) -> int:
        """Download one CelesTrak group and store it.

        ``force`` skips the configured refresh interval but never the
        2-hour minimum required by CelesTrak's usage policy.
        """
        self.store.ensure_group(group_id, kind="celestrak")
        group = self.store.get_group(group_id) or {}
        last = _parse_ts(group.get("last_fetch"))
        if last is not None:
            elapsed = datetime.now(UTC) - last
            if elapsed < MIN_REFRESH_INTERVAL:
                raise RefreshTooSoon(MIN_REFRESH_INTERVAL - elapsed)
            if not force and not self._is_stale(group):
                return 0
        async with self._lock:
            try:
                records = await self.client.fetch_group(group_id)
            except CelestrakError as exc:
                log.warning("Refresh of %s failed: %s", group_id, exc)
                self.store.mark_group_fetch(group_id, error=str(exc))
                raise
            count = await asyncio.to_thread(self.store.upsert_elements, records, group_id, "celestrak", True)
            self.store.mark_group_fetch(group_id)
            return count

    async def refresh_stale(self) -> dict[str, int | str]:
        """Refresh every auto-refresh group whose data is older than the interval."""
        results: dict[str, int | str] = {}
        groups = [g for g in self.store.list_groups() if g["kind"] == "celestrak" and g["auto_refresh"]]
        for i, group in enumerate(groups):
            if not self._is_stale(group):
                continue
            if i and self.settings.fetch_delay_seconds:
                await asyncio.sleep(self.settings.fetch_delay_seconds)
            try:
                results[group["id"]] = await self.refresh_group(group["id"])
            except RefreshTooSoon:
                results[group["id"]] = "skipped (refreshed < 2 h ago)"
            except CelestrakError as exc:
                results[group["id"]] = f"error: {exc}"
        if self.settings.satcat_enrich and any(isinstance(v, int) and v for v in results.values()):
            await self.enrich_from_satcat()
        self.last_cycle = datetime.now(UTC)
        return results

    async def enrich_from_satcat(self) -> int:
        try:
            rows = await self.client.fetch_satcat(self.settings.satcat_url)
        except CelestrakError as exc:
            log.warning("SATCAT enrichment failed: %s", exc)
            return 0
        n = await asyncio.to_thread(self.store.update_metadata, rows)
        log.info("SATCAT metadata applied to %d satellites", n)
        return n

    # ------------------------------------------------------------- lifecycle

    async def _loop(self) -> None:
        if self.settings.fetch_on_startup:
            await self._safe_cycle()
        while True:
            # Check hourly; each group is only downloaded when stale.
            await asyncio.sleep(3600)
            await self._safe_cycle()

    async def _safe_cycle(self) -> None:
        try:
            results = await self.refresh_stale()
            if results:
                log.info("Refresh cycle: %s", results)
        except Exception:  # pragma: no cover - never let the loop die
            log.exception("Refresh cycle crashed")

    def start(self) -> None:
        self._task = asyncio.create_task(self._loop(), name="orbitrack-updater")

    async def stop(self) -> None:
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        await self.client.aclose()
