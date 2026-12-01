"""Parsing and conversion of orbital element sets.

Orbitrack stores every element set internally as an **OMM** (CCSDS Orbit Mean
Elements Message) dictionary using the same keys CelesTrak publishes in its
JSON format. OMM supports 9-digit catalog numbers, whereas the legacy TLE
format stops at 99999 (CelesTrak ran out of 5-digit numbers in July 2026).

Accepted inputs:

* TLE in 2-line or 3-line (name + 2 lines) form, many satellites per text;
* OMM JSON (a single object or an array), as served by CelesTrak;
* OMM CSV with a header row, as served by CelesTrak.
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from typing import Any

from sgp4 import exporter
from sgp4 import omm as sgp4_omm
from sgp4.api import Satrec

OMM = dict[str, Any]

#: Keys required to initialise SGP4 from an OMM.
REQUIRED_KEYS = (
    "OBJECT_NAME",
    "NORAD_CAT_ID",
    "EPOCH",
    "MEAN_MOTION",
    "ECCENTRICITY",
    "INCLINATION",
    "RA_OF_ASC_NODE",
    "ARG_OF_PERICENTER",
    "MEAN_ANOMALY",
)

_FLOAT_KEYS = (
    "MEAN_MOTION",
    "ECCENTRICITY",
    "INCLINATION",
    "RA_OF_ASC_NODE",
    "ARG_OF_PERICENTER",
    "MEAN_ANOMALY",
    "BSTAR",
    "MEAN_MOTION_DOT",
    "MEAN_MOTION_DDOT",
)
_INT_KEYS = ("NORAD_CAT_ID", "EPHEMERIS_TYPE", "ELEMENT_SET_NO", "REV_AT_EPOCH")

# Unit conversions used by python-sgp4 (see sgp4/omm.py).
_NDOT_UNITS = 1036800.0 / math.pi
_NDDOT_UNITS = 2985984000.0 / 2.0 / math.pi


class ElementParseError(ValueError):
    """Raised when a text cannot be interpreted as orbital elements."""


# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------


def normalize_epoch(value: str) -> str:
    """Return the epoch as ``YYYY-MM-DDTHH:MM:SS.ffffff`` (UTC, no zone)."""
    text = str(value).strip().replace(" ", "T").rstrip("Z")
    text = re.sub(r"[+-]00:?00$", "", text)
    if "." not in text:
        text += ".000000"
    head, frac = text.split(".", 1)
    frac = (frac + "000000")[:6]
    dt = datetime.strptime(f"{head}.{frac}", "%Y-%m-%dT%H:%M:%S.%f")
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")


def epoch_datetime(omm: OMM) -> datetime:
    """Epoch of an OMM as an aware UTC datetime."""
    return datetime.strptime(omm["EPOCH"], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=UTC)


def normalize_omm(raw: dict[str, Any]) -> OMM:
    """Validate an OMM-like mapping and coerce its values to proper types.

    Unknown keys are kept, so extra metadata survives a round trip.
    """
    record = {str(k).strip().upper(): v for k, v in raw.items() if k is not None}
    missing = [k for k in REQUIRED_KEYS if record.get(k) in (None, "")]
    if missing:
        raise ElementParseError(f"OMM record is missing fields: {', '.join(missing)}")

    out: OMM = dict(record)
    try:
        for key in _FLOAT_KEYS:
            out[key] = float(record.get(key) or 0.0)
        for key in _INT_KEYS:
            default = 999 if key == "ELEMENT_SET_NO" else 0
            out[key] = int(float(record.get(key) or default))
    except (TypeError, ValueError) as exc:
        raise ElementParseError(f"Invalid numeric value in OMM: {exc}") from exc

    out["OBJECT_NAME"] = str(record["OBJECT_NAME"]).strip()
    out["OBJECT_ID"] = str(record.get("OBJECT_ID") or "").strip()
    out["CLASSIFICATION_TYPE"] = str(record.get("CLASSIFICATION_TYPE") or "U").strip() or "U"
    out["EPOCH"] = normalize_epoch(record["EPOCH"])

    if out["NORAD_CAT_ID"] <= 0:
        raise ElementParseError("NORAD_CAT_ID must be a positive integer")
    if not 0.0 <= out["ECCENTRICITY"] < 1.0:
        raise ElementParseError("ECCENTRICITY must be in [0, 1)")
    if out["MEAN_MOTION"] <= 0:
        raise ElementParseError("MEAN_MOTION must be positive")
    return out


# ---------------------------------------------------------------------------
# TLE
# ---------------------------------------------------------------------------


def tle_checksum(line: str) -> int:
    """Modulo-10 checksum of the first 68 characters of a TLE line."""
    total = 0
    for char in line[:68]:
        if char.isdigit():
            total += int(char)
        elif char == "-":
            total += 1
    return total % 10


def _check_line(line: str, number: str, strict: bool) -> None:
    if not line.startswith(number + " ") or len(line) < 69:
        raise ElementParseError(f"Malformed TLE line {number}: {line[:30]!r}")
    if strict and line[68].isdigit() and int(line[68]) != tle_checksum(line):
        raise ElementParseError(f"Checksum mismatch on TLE line {number}: {line[:30]!r}")


def _epoch_from_satrec(sat: Satrec) -> str:
    year = sat.epochyr + (1900 if sat.epochyr >= 57 else 2000)
    dt = datetime(year, 1, 1) + timedelta(days=sat.epochdays - 1)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")


def _intl_designator(raw: str) -> str:
    """Convert a TLE designator like ``98067A`` to OMM form ``1998-067A``."""
    raw = raw.strip()
    if len(raw) < 5 or not raw[:5].isdigit():
        return raw
    year = int(raw[:2])
    year += 1900 if year >= 57 else 2000
    return f"{year}-{raw[2:5]}{raw[5:]}"


def tle_to_omm(line1: str, line2: str, name: str | None = None, strict: bool = True) -> OMM:
    """Convert one TLE (two lines plus optional name) into an OMM dictionary."""
    line1, line2 = line1.rstrip(), line2.rstrip()
    _check_line(line1, "1", strict)
    _check_line(line2, "2", strict)
    try:
        sat = Satrec.twoline2rv(line1, line2)
    except Exception as exc:  # pragma: no cover - defensive, sgp4 rarely raises
        raise ElementParseError(f"Invalid TLE: {exc}") from exc

    norad = int(sat.satnum)
    if name:
        name = name.strip()
        if name.startswith("0 "):  # 3LE "line 0" convention
            name = name[2:].strip()
    record = {
        "OBJECT_NAME": name or f"NORAD {norad}",
        "OBJECT_ID": _intl_designator(line1[9:17]),
        "EPOCH": _epoch_from_satrec(sat),
        "MEAN_MOTION": sat.no_kozai * 720.0 / math.pi,
        "ECCENTRICITY": sat.ecco,
        "INCLINATION": math.degrees(sat.inclo),
        "RA_OF_ASC_NODE": math.degrees(sat.nodeo),
        "ARG_OF_PERICENTER": math.degrees(sat.argpo),
        "MEAN_ANOMALY": math.degrees(sat.mo),
        "EPHEMERIS_TYPE": 0,
        "CLASSIFICATION_TYPE": line1[7] if line1[7].strip() else "U",
        "NORAD_CAT_ID": norad,
        "ELEMENT_SET_NO": int(sat.elnum),
        "REV_AT_EPOCH": int(sat.revnum),
        "BSTAR": sat.bstar,
        "MEAN_MOTION_DOT": sat.ndot * _NDOT_UNITS,
        "MEAN_MOTION_DDOT": sat.nddot * _NDDOT_UNITS,
    }
    return normalize_omm(record)


def parse_tle_text(text: str, strict: bool = True) -> list[OMM]:
    """Parse any number of 2-line or 3-line TLE records."""
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    records: list[OMM] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("1 ") and i + 1 < len(lines) and lines[i + 1].startswith("2 "):
            records.append(tle_to_omm(line, lines[i + 1], None, strict))
            i += 2
        elif i + 2 < len(lines) and lines[i + 1].startswith("1 ") and lines[i + 2].startswith("2 "):
            records.append(tle_to_omm(lines[i + 1], lines[i + 2], line, strict))
            i += 3
        else:
            raise ElementParseError(f"Unexpected line {i + 1} in TLE text: {line[:40]!r}")
    return records


def omm_to_tle(omm: OMM) -> tuple[str, str] | None:
    """Export an OMM back to TLE lines, or ``None`` if the catalog number
    cannot be represented (above the Alpha-5 limit of 339999)."""
    if omm["NORAD_CAT_ID"] > 339999:
        return None
    try:
        return exporter.export_tle(omm_to_satrec(omm))
    except Exception:  # pragma: no cover - exporter limits
        return None


# ---------------------------------------------------------------------------
# OMM JSON / CSV
# ---------------------------------------------------------------------------


def parse_omm_json(text: str) -> list[OMM]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ElementParseError(f"Invalid JSON: {exc}") from exc
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ElementParseError("OMM JSON must be an object or an array of objects")
    return [normalize_omm(item) for item in data if isinstance(item, dict)]


def parse_omm_csv(text: str) -> list[OMM]:
    reader = csv.DictReader(io.StringIO(text.strip()))
    if not reader.fieldnames or "NORAD_CAT_ID" not in [f.strip().upper() for f in reader.fieldnames]:
        raise ElementParseError("OMM CSV must have a header row including NORAD_CAT_ID")
    return [normalize_omm(row) for row in reader]


def detect_format(text: str) -> str:
    """Guess the element format of ``text``: ``json``, ``csv`` or ``tle``."""
    stripped = text.lstrip()
    if stripped.startswith(("{", "[")):
        return "json"
    first = stripped.splitlines()[0] if stripped else ""
    if "NORAD_CAT_ID" in first.upper() and "," in first:
        return "csv"
    return "tle"


def parse_elements(text: str, fmt: str | None = None, strict: bool = True) -> list[OMM]:
    """Parse TLE, OMM JSON or OMM CSV text into a list of OMM dictionaries."""
    if not text or not text.strip():
        raise ElementParseError("No element data provided")
    fmt = (fmt or detect_format(text)).lower()
    if fmt == "json":
        records = parse_omm_json(text)
    elif fmt == "csv":
        records = parse_omm_csv(text)
    elif fmt in ("tle", "3le", "2le"):
        records = parse_tle_text(text, strict=strict)
    else:
        raise ElementParseError(f"Unknown format: {fmt}")
    if not records:
        raise ElementParseError("No satellites found in the provided data")
    return records


# ---------------------------------------------------------------------------
# SGP4 bridge
# ---------------------------------------------------------------------------


def omm_to_satrec(omm: OMM) -> Satrec:
    """Initialise an SGP4 ``Satrec`` from an OMM dictionary."""
    fields = {key: str(value) for key, value in omm.items()}
    fields.setdefault("OBJECT_ID", "")
    fields.setdefault("CLASSIFICATION_TYPE", "U")
    # sgp4's initializer slices OBJECT_ID[2:]; keep it well-formed.
    if not fields["OBJECT_ID"]:
        fields["OBJECT_ID"] = "0000-000A"
    sat = Satrec()
    sgp4_omm.initialize(sat, fields)
    return sat


def iter_unique(records: Iterable[OMM]) -> list[OMM]:
    """Keep only the newest element set per NORAD ID."""
    best: dict[int, OMM] = {}
    for rec in records:
        key = rec["NORAD_CAT_ID"]
        if key not in best or rec["EPOCH"] > best[key]["EPOCH"]:
            best[key] = rec
    return list(best.values())
