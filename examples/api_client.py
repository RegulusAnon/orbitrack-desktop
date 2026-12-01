#!/usr/bin/env python3
"""Minimal Orbitrack API client (Python standard library only).

Usage:
    python api_client.py                      # ISS over São Paulo
    python api_client.py 20580 48.85 2.35     # Hubble over Paris
"""

import json
import os
import sys
import urllib.parse
import urllib.request

BASE = os.environ.get("ORBITRACK_URL", "http://127.0.0.1:8765").rstrip("/") + "/api/v1"


def get(path: str, **params) -> dict:
    url = f"{BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def main() -> None:
    norad = int(sys.argv[1]) if len(sys.argv) > 1 else 25544
    lat = float(sys.argv[2]) if len(sys.argv) > 2 else -23.55
    lon = float(sys.argv[3]) if len(sys.argv) > 3 else -46.63

    sat = get(f"/satellites/{norad}")
    orbit = sat["orbit"]
    print(f"{sat['name']} (NORAD {norad}) – {orbit['orbit_class']}, period {orbit['period_minutes']:.1f} min, "
          f"elements {orbit['element_age_days']:.1f} days old")

    pos = get(f"/satellites/{norad}/position", lat=lat, lon=lon)
    look = pos["look"]
    print(f"Now: lat {pos['latitude']:.3f}°, lon {pos['longitude']:.3f}°, alt {pos['altitude_km']:.1f} km, "
          f"{pos['speed_km_s']:.2f} km/s")
    print(f"Seen from ({lat}, {lon}): az {look['azimuth_deg']:.1f}°, el {look['elevation_deg']:.1f}°, "
          f"range {look['range_km']:.0f} km {'(visible)' if look['visible'] else ''}")

    passes = get(f"/satellites/{norad}/passes", lat=lat, lon=lon, days=2, min_elevation=10)["passes"]
    print(f"\nNext {len(passes)} passes above 10° (UTC):")
    for p in passes:
        rise = p["rise"]["time"][:19] if p["rise"] else "in progress"
        print(f"  {rise}  max {p['max_elevation_deg']:>5.1f}°  duration {p['duration_s'] or 0:>4d} s")


if __name__ == "__main__":
    main()
