# Orbitrack REST API

Base URL: `http://127.0.0.1:8765/api/v1` (while Orbitrack Desktop is running, or with `Orbitrack.exe --server-only`) — interactive documentation at `/docs` (Swagger UI) and `/redoc`; the raw OpenAPI schema is at `/openapi.json`.

Conventions:

- Times are ISO 8601. Without a zone they are treated as UTC. Responses use UTC with a `Z` suffix.
- Distances in km (observer altitude in metres: `alt_m`), angles in degrees, speeds in km/s.
- Coordinates: geodetic WGS84 latitude/longitude; `position_ecef_km` is Earth-fixed (ITRS); `position_eci_km` / `velocity_eci_km_s` are inertial (GCRS, from SGP4's TEME output).
- Errors return `{"detail": "..."}` with an HTTP status (404 unknown satellite, 422 invalid input or propagation failure, 429 refresh too soon, 502 CelesTrak unavailable, 401 missing admin token).
- Endpoints marked 🔒 require `Authorization: Bearer <ADMIN_TOKEN>` when `ADMIN_TOKEN` is configured.

## System

### `GET /health`

```json
{"status": "ok", "version": "1.0.0", "satellites": 9876, "groups": 12, "last_refresh_cycle": "2026-12-01T06:00:02+00:00"}
```

### `GET /config`

Runtime settings used by the web UI (imagery provider, default groups, whether writes are protected).

## Catalog

### `GET /satellites`

| Parameter | Description |
| --- | --- |
| `q` | Text: name, NORAD ID, international designator or operator |
| `group` | Group id; repeat (`group=a&group=b`) or comma-separate (`group=a,b`) |
| `operator` | Operator (substring) |
| `limit`, `offset` | Pagination (limit ≤ 1000) |

```json
{"total": 1, "limit": 100, "offset": 0, "items": [
  {"norad_id": 25544, "name": "ISS (ZARYA)", "object_id": "1998-067A", "epoch": "2026-11-30T21:14:05.123456",
   "operator": "NASA / Roscosmos / ESA / JAXA / CSA", "country": "International", "object_type": null,
   "launch_date": null, "source": "celestrak", "groups": ["stations", "visual"]}
]}
```

### `GET /satellites/elements`

Same filters plus `ids=25544,20580`; returns the summaries above with the full `omm` element set. This is what the browser uses to propagate satellites itself (e.g. with `satellite.js` `json2satrec`).

### `GET /satellites/{norad_id}`

Summary + `omm` + derived `orbit` (`period_minutes`, `semi_major_axis_km`, `apogee_km`, `perigee_km`, `inclination_deg`, `eccentricity`, `orbit_class`, `mean_motion_rev_day`, `element_age_days`) + `tle` (two lines, or `null` for catalog numbers above 339999).

### `GET /satellites/{norad_id}/tle`

`text/plain` 3-line TLE (name, line 1, line 2).

## Positions

### `GET /satellites/{norad_id}/position`

| Parameter | Description |
| --- | --- |
| `time` | ISO time (default: now) |
| `lat`, `lon`, `alt_m` | Optional observer; adds `look` |

```json
{"norad_id": 25544, "name": "ISS (ZARYA)", "time": "2026-12-01T10:37:38Z",
 "latitude": -21.93, "longitude": -45.11, "altitude_km": 419.2, "speed_km_s": 7.66,
 "position_eci_km": [...], "velocity_eci_km_s": [...], "position_ecef_km": [...],
 "look": {"elevation_deg": 48.4, "azimuth_deg": 132.1, "range_km": 555.0, "range_rate_km_s": -0.02, "visible": true}}
```

### `GET /positions`

Many satellites at once: `ids=...` and/or `group=...`, optional `time`, observer and `limit` (≤ 5000). Returns `{time, positions: [...], errors: [{norad_id, error}]}` — satellites that SGP4 cannot propagate (e.g. decayed) are listed in `errors`.

### `GET /satellites/{norad_id}/track`

Ground track: `start` (default now), `minutes` (default one orbital period, ≤ 7 days), `step` seconds (1–3600). The number of points is capped by `MAX_TRACK_POINTS` (the step grows if needed).

```json
[{"time": "2026-12-01T10:00:00Z", "latitude": 12.3, "longitude": -60.1, "altitude_km": 421.0}, ...]
```

### `GET /satellites/{norad_id}/passes`

| Parameter | Default | Description |
| --- | --- | --- |
| `lat`, `lon` | required | Observer |
| `alt_m` | 0 | Observer altitude (m) |
| `start` | now | Search start |
| `days` | 2 | Window (capped by `MAX_PASSES_DAYS`) |
| `min_elevation` | 10 | Degrees above the horizon |

Each pass has `rise`, `culmination`, `set` (each `{time, elevation_deg, azimuth_deg, range_km}`), `max_elevation_deg` and `duration_s`. A pass already in progress at `start` has `rise: null`; a pass still in progress at the end of the window has `set: null`.

## Groups and data

| Endpoint | Description |
| --- | --- |
| `GET /groups` | Cached groups: `id`, `label`, `category`, `kind` (`celestrak`/`custom`/`demo`), `auto_refresh`, `last_fetch`, `last_error`, `count` |
| `GET /groups/catalog` | Well-known CelesTrak groups (any valid CelesTrak group name can be imported) |
| `GET /operators` | Operators with satellite counts |
| `POST /groups/import` 🔒 | Body `{"group": "oneweb", "auto_refresh": true}` – downloads the group now |
| `POST /groups/{id}/refresh` 🔒 | Re-download a CelesTrak group (at most once every 2 h, else 429 with `Retry-After`) |
| `DELETE /groups/{id}` 🔒 | Remove a group; satellites in no other group are removed |
| `POST /elements` 🔒 | Multipart form: `text` **or** `file`, `group` (default `custom`), optional `label`, `format` (`tle`/`json`/`csv`, auto-detected), `strict` (reject bad TLE checksums, default true) |

Upload examples:

```bash
# Paste text
curl -F group=my-sats -F 'text=<sample-tle.txt' http://127.0.0.1:8765/api/v1/elements
# Send a file, with an admin token
curl -H "Authorization: Bearer $ADMIN_TOKEN" -F group=my-sats -F file=@sample-omm.json \
     http://127.0.0.1:8765/api/v1/elements
```

Conflict rule when a NORAD ID already exists: demo data is always replaced; an explicit upload always wins; otherwise the newest epoch wins.

## Desktop bridge

Used by the bundled UI to stay in sync with the native window; harmless to call from scripts.

| Endpoint | Description |
| --- | --- |
| `GET /desktop/info` | `{"edition": "desktop", "version", "theme", "language", "footer", "data_dir"}` |
| `POST /desktop/theme` | `{"theme": "light" \| "dark"}` – switches the native window theme |
| `POST /desktop/language` | `{"language": "en" \| "pt" \| "es" \| "fr" \| "ru"}` – switches the menus' language |
| `POST /desktop/webgl-error` | `{"message": "..."}` – asks the user to restart with software rendering |
