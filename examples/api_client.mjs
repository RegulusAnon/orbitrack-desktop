// Minimal Orbitrack API client for Node.js 18+ (or any modern browser).
// Usage: node api_client.mjs [group]      e.g. node api_client.mjs gps-ops

const BASE = (process.env.ORBITRACK_URL ?? 'http://127.0.0.1:8765').replace(/\/$/, '') + '/api/v1';
const group = process.argv[2] ?? 'stations';

const res = await fetch(`${BASE}/positions?group=${encodeURIComponent(group)}`);
if (!res.ok) throw new Error(`${res.status} ${await res.text()}`);
const { time, positions, errors } = await res.json();

console.log(`Positions of group "${group}" at ${time}`);
console.table(
  positions.map((p) => ({
    name: p.name,
    norad: p.norad_id,
    lat: p.latitude.toFixed(2),
    lon: p.longitude.toFixed(2),
    alt_km: p.altitude_km.toFixed(0),
    speed_km_s: p.speed_km_s.toFixed(2),
  })),
);
if (errors.length) console.warn('Propagation errors:', errors);
