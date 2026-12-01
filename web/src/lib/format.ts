/** Small formatting and persistence helpers. */

import { useEffect, useState } from 'react';

export function fmtNumber(value: number | null | undefined, digits = 1, locale?: string): string {
  if (value === null || value === undefined || !Number.isFinite(value)) return '—';
  return value.toLocaleString(locale, { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

export function fmtLat(lat: number, locale?: string): string {
  return `${fmtNumber(Math.abs(lat), 3, locale)}° ${lat >= 0 ? 'N' : 'S'}`;
}

export function fmtLon(lon: number, locale?: string): string {
  return `${fmtNumber(Math.abs(lon), 3, locale)}° ${lon >= 0 ? 'E' : 'W'}`;
}

export function fmtDateTime(date: Date | string, locale?: string, withSeconds = true): string {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleString(locale, {
    year: 'numeric',
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: withSeconds ? '2-digit' : undefined,
  });
}

export function fmtTime(date: Date | string, locale?: string): string {
  const d = typeof date === 'string' ? new Date(date) : date;
  return d.toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

export function fmtDuration(seconds: number | null | undefined): string {
  if (seconds === null || seconds === undefined) return '—';
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds % 60);
  return `${m}m ${String(s).padStart(2, '0')}s`;
}

const COMPASS = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW'];
export const compass = (azimuthDeg: number) => COMPASS[Math.round(azimuthDeg / 22.5) % 16];

/** Convert a Date to the value of an <input type="datetime-local"> in local time. */
export function toLocalInput(date: Date): string {
  const off = date.getTimezoneOffset() * 60_000;
  return new Date(date.getTime() - off).toISOString().slice(0, 16);
}

/** useState persisted to localStorage (falls back to memory if unavailable). */
export function usePersistentState<T>(key: string, initial: T | (() => T)) {
  const [value, setValue] = useState<T>(() => {
    try {
      const raw = localStorage.getItem(key);
      if (raw !== null) return JSON.parse(raw) as T;
    } catch {
      /* ignore */
    }
    return typeof initial === 'function' ? (initial as () => T)() : initial;
  });
  useEffect(() => {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch {
      /* ignore */
    }
  }, [key, value]);
  return [value, setValue] as const;
}
