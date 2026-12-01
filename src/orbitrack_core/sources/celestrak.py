"""Client for CelesTrak public GP (element set) and SATCAT data.

CelesTrak is a free public service: please respect its usage policy
(https://celestrak.org/usage-policy.php). Orbitrack never downloads the same
group more than once every two hours and waits between group downloads.
"""

from __future__ import annotations

import csv
import io
import logging

import httpx

from ..orbit.elements import OMM, ElementParseError, iter_unique, parse_omm_json

log = logging.getLogger(__name__)


class CelestrakError(RuntimeError):
    """Raised when CelesTrak returns an error or unusable data."""


class CelestrakClient:
    def __init__(
        self,
        base_url: str = "https://celestrak.org",
        timeout: float = 30.0,
        user_agent: str = "Orbitrack",
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={"User-Agent": user_agent, "Accept": "application/json, text/plain"},
            follow_redirects=True,
            transport=transport,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _get_gp(self, params: dict[str, str]) -> list[OMM]:
        url = f"{self.base_url}/NORAD/elements/gp.php"
        try:
            response = await self._client.get(url, params={**params, "FORMAT": "JSON"})
        except httpx.HTTPError as exc:
            raise CelestrakError(f"Network error contacting CelesTrak: {exc}") from exc
        if response.status_code != 200:
            raise CelestrakError(f"CelesTrak answered HTTP {response.status_code}: {response.text[:200]}")
        text = response.text.strip()
        if not text.startswith("["):
            # e.g. "No GP data found" or a rate-limit notice.
            raise CelestrakError(f"CelesTrak returned no element data: {text[:200]}")
        try:
            return iter_unique(parse_omm_json(text))
        except ElementParseError as exc:
            raise CelestrakError(f"Could not parse CelesTrak data: {exc}") from exc

    async def fetch_group(self, group: str) -> list[OMM]:
        """Download all element sets of a CelesTrak group (e.g. ``stations``)."""
        records = await self._get_gp({"GROUP": group})
        log.info("Downloaded %d element sets for group %s", len(records), group)
        return records

    async def fetch_catnr(self, norad_id: int) -> list[OMM]:
        """Download the element set of a single catalog number."""
        return await self._get_gp({"CATNR": str(norad_id)})

    async def fetch_satcat(self, url: str) -> list[dict]:
        """Download the SATCAT CSV and return metadata rows."""
        try:
            response = await self._client.get(url)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise CelestrakError(f"Could not download SATCAT: {exc}") from exc
        return parse_satcat_csv(response.text)


def parse_satcat_csv(text: str) -> list[dict]:
    """Parse CelesTrak's SATCAT CSV format into metadata dictionaries."""
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        try:
            norad = int(row.get("NORAD_CAT_ID") or 0)
        except ValueError:
            continue
        if norad <= 0:
            continue
        rows.append(
            {
                "norad_id": norad,
                "country": (row.get("OWNER") or None),
                "object_type": (row.get("OBJECT_TYPE") or None),
                "launch_date": (row.get("LAUNCH_DATE") or None),
            }
        )
    return rows
