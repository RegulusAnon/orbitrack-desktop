"""Static knowledge: known CelesTrak groups and operator heuristics.

Extend ``KNOWN_GROUPS`` to expose more CelesTrak groups in the UI, and
``OPERATOR_RULES`` to recognise more operators from object names. Any CelesTrak
group name can also be imported at runtime even if it is not listed here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class GroupInfo:
    id: str
    label: str
    category: str


#: Selection of CelesTrak "GP" groups (https://celestrak.org/NORAD/elements/).
KNOWN_GROUPS: tuple[GroupInfo, ...] = (
    GroupInfo("stations", "Space stations", "Special interest"),
    GroupInfo("visual", "100 (or so) brightest", "Special interest"),
    GroupInfo("last-30-days", "Launched in the last 30 days", "Special interest"),
    GroupInfo("active", "All active satellites", "Special interest"),
    GroupInfo("analyst", "Analyst satellites", "Special interest"),
    GroupInfo("weather", "Weather", "Weather & Earth"),
    GroupInfo("noaa", "NOAA", "Weather & Earth"),
    GroupInfo("goes", "GOES", "Weather & Earth"),
    GroupInfo("resource", "Earth resources", "Weather & Earth"),
    GroupInfo("sarsat", "Search & rescue (SARSAT)", "Weather & Earth"),
    GroupInfo("dmc", "Disaster Monitoring", "Weather & Earth"),
    GroupInfo("tdrss", "Tracking and Data Relay (TDRSS)", "Weather & Earth"),
    GroupInfo("argos", "ARGOS Data Collection", "Weather & Earth"),
    GroupInfo("planet", "Planet", "Weather & Earth"),
    GroupInfo("spire", "Spire", "Weather & Earth"),
    GroupInfo("geo", "Active geosynchronous", "Communications"),
    GroupInfo("starlink", "Starlink", "Communications"),
    GroupInfo("oneweb", "OneWeb", "Communications"),
    GroupInfo("kuiper", "Amazon Kuiper", "Communications"),
    GroupInfo("qianfan", "Qianfan", "Communications"),
    GroupInfo("iridium-NEXT", "Iridium NEXT", "Communications"),
    GroupInfo("globalstar", "Globalstar", "Communications"),
    GroupInfo("orbcomm", "Orbcomm", "Communications"),
    GroupInfo("intelsat", "Intelsat", "Communications"),
    GroupInfo("ses", "SES", "Communications"),
    GroupInfo("amateur", "Amateur radio", "Communications"),
    GroupInfo("satnogs", "SatNOGS", "Communications"),
    GroupInfo("x-comm", "Experimental comm", "Communications"),
    GroupInfo("other-comm", "Other comm", "Communications"),
    GroupInfo("gnss", "GNSS (all)", "Navigation"),
    GroupInfo("gps-ops", "GPS operational", "Navigation"),
    GroupInfo("glo-ops", "GLONASS operational", "Navigation"),
    GroupInfo("galileo", "Galileo", "Navigation"),
    GroupInfo("beidou", "BeiDou", "Navigation"),
    GroupInfo("sbas", "SBAS", "Navigation"),
    GroupInfo("science", "Space & Earth science", "Scientific"),
    GroupInfo("geodetic", "Geodetic", "Scientific"),
    GroupInfo("engineering", "Engineering", "Scientific"),
    GroupInfo("education", "Education", "Scientific"),
    GroupInfo("military", "Miscellaneous military", "Miscellaneous"),
    GroupInfo("radar", "Radar calibration", "Miscellaneous"),
    GroupInfo("cubesat", "CubeSats", "Miscellaneous"),
    GroupInfo("other", "Other", "Miscellaneous"),
)

KNOWN_GROUPS_BY_ID = {g.id: g for g in KNOWN_GROUPS}

#: Valid group identifiers (CelesTrak style or custom upload names).
GROUP_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")


#: (regex on OBJECT_NAME, operator, country) – first match wins.
OPERATOR_RULES: tuple[tuple[str, str, str], ...] = (
    (r"^ISS\b|^ISS \(", "NASA / Roscosmos / ESA / JAXA / CSA", "International"),
    (r"^(CSS|TIANHE|WENTIAN|MENGTIAN|SHENZHOU|TIANZHOU)", "CMSA", "China"),
    (r"^(SOYUZ|PROGRESS)", "Roscosmos", "Russia"),
    (r"^(CREW DRAGON|DRAGON|CRS-)", "SpaceX / NASA", "USA"),
    (r"^STARLINK", "SpaceX", "USA"),
    (r"^ONEWEB", "Eutelsat OneWeb", "UK"),
    (r"^KUIPER", "Amazon", "USA"),
    (r"^(QIANFAN|G60)", "Shanghai Spacecom (SSST)", "China"),
    (r"^IRIDIUM", "Iridium", "USA"),
    (r"^GLOBALSTAR", "Globalstar", "USA"),
    (r"^ORBCOMM", "ORBCOMM", "USA"),
    (r"^INTELSAT|^IS-", "Intelsat", "Luxembourg"),
    (r"^SES|^ASTRA", "SES", "Luxembourg"),
    (r"^(GPS|NAVSTAR)", "US Space Force", "USA"),
    (r"^(COSMOS|GLONASS)", "Roscosmos / Russian MoD", "Russia"),
    (r"^(GSAT0|GALILEO)", "EU / ESA", "Europe"),
    (r"^BEIDOU", "CNSA", "China"),
    (r"^(NOAA|GOES|JPSS|SUOMI NPP)", "NOAA", "USA"),
    (r"^(METOP|METEOSAT|MTG|MSG)", "EUMETSAT", "Europe"),
    (r"^(METEOR|ELEKTRO|ARKTIKA)", "Roshydromet", "Russia"),
    (r"^(FENGYUN|FY-)", "CMA", "China"),
    (r"^(HIMAWARI)", "JMA", "Japan"),
    (r"^(LANDSAT)", "USGS / NASA", "USA"),
    (r"^(SENTINEL)", "ESA / Copernicus", "Europe"),
    (r"^(HST|HUBBLE|TERRA|AQUA|AURA|SWIFT|FERMI|TESS|ICESAT|GRACE|SMAP|TDRS|OCO)", "NASA", "USA"),
    (r"^(FLOCK|SKYSAT|PLANET|DOVE|PELICAN)", "Planet Labs", "USA"),
    (r"^LEMUR", "Spire Global", "USA"),
    (r"^(CBERS)", "INPE / CAST", "Brazil / China"),
    (r"^(AMAZONIA|SCD)", "INPE", "Brazil"),
)

_COMPILED_RULES = tuple((re.compile(p, re.IGNORECASE), op, c) for p, op, c in OPERATOR_RULES)


def guess_operator(name: str) -> tuple[str | None, str | None]:
    """Best-effort operator and country from an object name."""
    for pattern, operator, country in _COMPILED_RULES:
        if pattern.search(name or ""):
            return operator, country
    return None, None
