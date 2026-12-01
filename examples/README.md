# Examples

| File | What it is |
| --- | --- |
| `sample-tle.txt` | 3-line TLEs (the ISS set is a real historical element set; the others are the synthetic demo orbits). Import with *File → Import TLE / OMM file…* |
| `sample-omm.json`, `sample-omm.csv` | OMM in CelesTrak's JSON and CSV layouts. |
| `api_client.py` | Python (standard library only): position, look angles and passes. |
| `api_client.mjs` | Node.js 18+: positions of a whole group. |
| `curl.sh` | Tour of the REST API with curl (Git Bash / WSL / Linux). |

The scripts talk to the local API of the running app (`http://127.0.0.1:8765`). Override with `ORBITRACK_URL`, or start a headless server with `Orbitrack.exe --server-only`.

```powershell
python examples\api_client.py 25544 -23.55 -46.63
node examples\api_client.mjs gps-ops
```
