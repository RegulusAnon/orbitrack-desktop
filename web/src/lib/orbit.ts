/**
 * Client-side orbital mechanics helpers built on satellite.js (SGP4/SDP4).
 *
 * The browser propagates satellites itself so the globe animates smoothly at
 * any time-warp without round-trips to the server. All functions here are pure
 * and free of Cesium so they can run in a Web Worker and in unit tests.
 */

import {
  degreesToRadians,
  ecfToLookAngles,
  eciToEcf,
  eciToGeodetic,
  gstime,
  jday,
  json2satrec,
  propagate,
  radiansToDegrees,
  shadowFraction,
  sunPos,
  type SatRec,
} from 'satellite.js';
import type { Observer, OMM } from '../types';

export const EARTH_RADIUS_KM = 6378.137;
const MU = 398600.8; // km^3/s^2 (WGS-72, as used by SGP4)

export type Vec3 = [number, number, number];

export interface GeoState {
  latitude: number; // deg
  longitude: number; // deg
  altitudeKm: number;
  speedKmS: number;
  ecefKm: Vec3;
}

export interface Look {
  azimuthDeg: number;
  elevationDeg: number;
  rangeKm: number;
}

/** Create an SGP4 record from an OMM (CelesTrak JSON). Returns null on bad data. */
export function satrecFromOmm(omm: OMM): SatRec | null {
  const numeric = [omm.MEAN_MOTION, omm.ECCENTRICITY, omm.INCLINATION, omm.RA_OF_ASC_NODE, omm.MEAN_ANOMALY];
  if (!numeric.every((v) => Number.isFinite(Number(v))) || !(Number(omm.MEAN_MOTION) > 0)) return null;
  try {
    const rec = json2satrec(omm as Parameters<typeof json2satrec>[0]);
    return rec.error ? null : rec;
  } catch {
    return null;
  }
}

/** ECI (TEME) state at a date, or null when SGP4 fails (e.g. decayed). */
export function eciState(satrec: SatRec, date: Date) {
  const pv = propagate(satrec, date);
  if (!pv || !pv.position || typeof pv.position === 'boolean') return null;
  const { x, y, z } = pv.position;
  if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) return null;
  return pv;
}

/** Earth-fixed position in kilometres. */
export function ecefKm(satrec: SatRec, date: Date): Vec3 | null {
  const pv = eciState(satrec, date);
  if (!pv) return null;
  const p = eciToEcf(pv.position, gstime(date));
  return [p.x, p.y, p.z];
}

/** Geodetic position, altitude and inertial speed. */
export function geoState(satrec: SatRec, date: Date): GeoState | null {
  const pv = eciState(satrec, date);
  if (!pv) return null;
  const gmst = gstime(date);
  const gd = eciToGeodetic(pv.position, gmst);
  const ecf = eciToEcf(pv.position, gmst);
  const v = pv.velocity;
  return {
    latitude: radiansToDegrees(gd.latitude),
    longitude: normalizeLon(radiansToDegrees(gd.longitude)),
    altitudeKm: gd.height,
    speedKmS: Math.hypot(v.x, v.y, v.z),
    ecefKm: [ecf.x, ecf.y, ecf.z],
  };
}

/** Azimuth / elevation / range seen from an observer. */
export function lookAngles(satrec: SatRec, date: Date, observer: Observer): Look | null {
  const ecf = ecefKm(satrec, date);
  if (!ecf) return null;
  const look = ecfToLookAngles(
    {
      latitude: degreesToRadians(observer.latitude),
      longitude: degreesToRadians(observer.longitude),
      height: observer.altitudeM / 1000,
    },
    { x: ecf[0], y: ecf[1], z: ecf[2] },
  );
  return {
    azimuthDeg: (radiansToDegrees(look.azimuth) + 360) % 360,
    elevationDeg: radiansToDegrees(look.elevation),
    rangeKm: look.rangeSat,
  };
}

/** True when the satellite is in sunlight (not in Earth's shadow). */
export function isSunlit(satrec: SatRec, date: Date): boolean | null {
  const pv = eciState(satrec, date);
  if (!pv) return null;
  const jd = jday(date);
  const sun = sunPos(jd).rsun;
  return shadowFraction(sun, pv.position) < 0.5;
}

/** Orbital period in minutes from the OMM mean motion (rev/day). */
export function periodMinutes(omm: Pick<OMM, 'MEAN_MOTION'>): number {
  return 1440 / omm.MEAN_MOTION;
}

/** Apogee/perigee altitudes (km) from mean elements. */
export function apsides(omm: Pick<OMM, 'MEAN_MOTION' | 'ECCENTRICITY'>) {
  const n = (omm.MEAN_MOTION * 2 * Math.PI) / 86400;
  const a = Math.cbrt(MU / (n * n));
  return {
    semiMajorAxisKm: a,
    apogeeKm: a * (1 + omm.ECCENTRICITY) - EARTH_RADIUS_KM,
    perigeeKm: a * (1 - omm.ECCENTRICITY) - EARTH_RADIUS_KM,
  };
}

export type OrbitClass = 'LEO' | 'MEO' | 'GEO' | 'HEO';

export function orbitClass(omm: Pick<OMM, 'MEAN_MOTION' | 'ECCENTRICITY'>): OrbitClass {
  const { apogeeKm } = apsides(omm);
  const period = periodMinutes(omm);
  if (omm.ECCENTRICITY > 0.25) return 'HEO';
  if (period > 1300) return 'GEO';
  if (apogeeKm < 2000) return 'LEO';
  return 'MEO';
}

/**
 * Points of one full orbit as seen in an inertial frame, expressed in the
 * Earth-fixed frame of `date`. This draws the familiar closed orbit ellipse
 * around the globe (instead of a spiral).
 */
export function orbitRingEcef(satrec: SatRec, omm: OMM, date: Date, samples = 180): Vec3[] {
  const period = periodMinutes(omm) * 60_000;
  const gmst = gstime(date);
  const points: Vec3[] = [];
  for (let i = 0; i <= samples; i++) {
    const t = new Date(date.getTime() + (i / samples) * period - period / 2);
    const pv = eciState(satrec, t);
    if (!pv) continue;
    const p = eciToEcf(pv.position, gmst);
    points.push([p.x, p.y, p.z]);
  }
  return points;
}

/** Sub-satellite points between two offsets (minutes) around `date`. */
export function groundTrack(
  satrec: SatRec,
  date: Date,
  fromMinutes: number,
  toMinutes: number,
  stepSeconds = 30,
): { lon: number; lat: number }[] {
  const out: { lon: number; lat: number }[] = [];
  const steps = Math.max(1, Math.round(((toMinutes - fromMinutes) * 60) / stepSeconds));
  for (let i = 0; i <= steps; i++) {
    const t = new Date(date.getTime() + (fromMinutes * 60 + i * stepSeconds) * 1000);
    const s = geoState(satrec, t);
    if (s) out.push({ lon: s.longitude, lat: s.latitude });
  }
  return out;
}

/** Half-angle (radians, at Earth's centre) of the area that sees the satellite. */
export function footprintCentralAngle(altitudeKm: number): number {
  return Math.acos(EARTH_RADIUS_KM / (EARTH_RADIUS_KM + Math.max(0, altitudeKm)));
}

export function normalizeLon(lon: number): number {
  return ((((lon + 180) % 360) + 360) % 360) - 180;
}

/** Days between the element-set epoch and `date`. */
export function elementAgeDays(omm: Pick<OMM, 'EPOCH'>, date: Date): number {
  const epoch = Date.parse(omm.EPOCH.endsWith('Z') ? omm.EPOCH : `${omm.EPOCH}Z`);
  return (date.getTime() - epoch) / 86_400_000;
}
