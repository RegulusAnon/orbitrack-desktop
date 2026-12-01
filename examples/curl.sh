#!/usr/bin/env bash
# A short tour of the Orbitrack REST API. Requires curl (and jq for pretty output).
set -euo pipefail
BASE="${ORBITRACK_URL:-http://127.0.0.1:8765}/api/v1"
pp() { if command -v jq >/dev/null; then jq "$@"; else cat; fi; }

echo "== Health";                curl -s "$BASE/health" | pp .
echo "== Search 'starlink'";     curl -s "$BASE/satellites?q=starlink&limit=3" | pp '.items[] | {norad_id, name}'
echo "== ISS details";           curl -s "$BASE/satellites/25544" | pp '{name, orbit}'
echo "== ISS as TLE";            curl -s "$BASE/satellites/25544/tle"
echo "== ISS position + look angles from Rio de Janeiro"
curl -s "$BASE/satellites/25544/position?lat=-22.91&lon=-43.17" | pp '{latitude, longitude, altitude_km, look}'
echo "== Ground track, next 20 min every 5 min"
curl -s "$BASE/satellites/25544/track?minutes=20&step=300" | pp .
echo "== Passes over Lisbon (2 days, >15°)"
curl -s "$BASE/satellites/25544/passes?lat=38.72&lon=-9.14&days=2&min_elevation=15" | pp '.passes[] | {rise: .rise.time, max: .max_elevation_deg}'
echo "== Upload sample TLEs to group 'samples'"
curl -s -F group=samples -F file=@"$(dirname "$0")/sample-tle.txt" "$BASE/elements" ${ADMIN_TOKEN:+-H "Authorization: Bearer $ADMIN_TOKEN"} | pp .
