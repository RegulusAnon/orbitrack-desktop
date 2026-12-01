import { describe, expect, it } from 'vitest';
import type { OMM } from '../../types';
import {
  apsides,
  footprintCentralAngle,
  geoState,
  groundTrack,
  lookAngles,
  normalizeLon,
  orbitClass,
  periodMinutes,
  satrecFromOmm,
} from '../orbit';

const ISS: OMM = {
  OBJECT_NAME: 'ISS (ZARYA)',
  OBJECT_ID: '1998-067A',
  EPOCH: '2026-12-01T00:00:00.000000',
  MEAN_MOTION: 15.5,
  ECCENTRICITY: 0.0005,
  INCLINATION: 51.64,
  RA_OF_ASC_NODE: 210,
  ARG_OF_PERICENTER: 0,
  MEAN_ANOMALY: 15,
  NORAD_CAT_ID: 25544,
  BSTAR: 0.00025,
  MEAN_MOTION_DOT: 0,
  MEAN_MOTION_DDOT: 0,
  ELEMENT_SET_NO: 999,
};

const GEO: OMM = { ...ISS, NORAD_CAT_ID: 41866, MEAN_MOTION: 1.0027, INCLINATION: 0.05, BSTAR: 0 };

describe('orbit helpers', () => {
  it('builds a satrec and propagates a LEO satellite', () => {
    const rec = satrecFromOmm(ISS)!;
    expect(rec).not.toBeNull();
    const s = geoState(rec, new Date('2026-12-01T00:30:00Z'))!;
    expect(s.altitudeKm).toBeGreaterThan(350);
    expect(s.altitudeKm).toBeLessThan(470);
    expect(s.speedKmS).toBeGreaterThan(7.5);
    expect(Math.abs(s.latitude)).toBeLessThanOrEqual(51.7);
  });

  it('classifies orbits and derives parameters', () => {
    expect(orbitClass(ISS)).toBe('LEO');
    expect(orbitClass(GEO)).toBe('GEO');
    expect(periodMinutes(ISS)).toBeCloseTo(92.9, 1);
    const a = apsides(GEO);
    expect(a.apogeeKm).toBeGreaterThan(35_700);
    expect(a.apogeeKm).toBeLessThan(35_900);
  });

  it('computes look angles and ground tracks', () => {
    const rec = satrecFromOmm(ISS)!;
    const date = new Date('2026-12-01T01:00:00Z');
    const look = lookAngles(rec, date, { latitude: -23.55, longitude: -46.63, altitudeM: 760 })!;
    expect(look.elevationDeg).toBeGreaterThanOrEqual(-90);
    expect(look.azimuthDeg).toBeGreaterThanOrEqual(0);
    expect(look.azimuthDeg).toBeLessThan(360);
    const track = groundTrack(rec, date, 0, 10, 60);
    expect(track).toHaveLength(11);
  });

  it('handles helpers', () => {
    expect(normalizeLon(190)).toBe(-170);
    expect(normalizeLon(-190)).toBe(170);
    expect(footprintCentralAngle(0)).toBe(0);
    expect(footprintCentralAngle(35786)).toBeGreaterThan(1.4);
  });

  it('rejects invalid elements', () => {
    expect(satrecFromOmm({ ...ISS, MEAN_MOTION: Number.NaN })).toBeNull();
  });
});
