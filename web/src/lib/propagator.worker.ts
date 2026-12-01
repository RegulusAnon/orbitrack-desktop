/// <reference lib="webworker" />
/**
 * Web Worker that propagates many satellites at once (SGP4) off the UI thread.
 *
 * Protocol:
 *   -> { type: 'init', omms: OMM[] }            build SGP4 records
 *   -> { type: 'propagate', time: number, id }   epoch milliseconds
 *   <- { type: 'positions', id, time, positions: Float64Array }
 *      positions holds x,y,z (metres, Earth-fixed) per satellite in init order;
 *      NaN marks a satellite that could not be propagated.
 */

import { eciToEcf, gstime, propagate, type SatRec } from 'satellite.js';
import type { OMM } from '../types';
import { satrecFromOmm } from './orbit';

type InMessage = { type: 'init'; omms: OMM[] } | { type: 'propagate'; time: number; id: number };

let satrecs: (SatRec | null)[] = [];

self.onmessage = (event: MessageEvent<InMessage>) => {
  const msg = event.data;
  if (msg.type === 'init') {
    satrecs = msg.omms.map(satrecFromOmm);
    self.postMessage({ type: 'ready', count: satrecs.length });
    return;
  }
  if (msg.type === 'propagate') {
    const date = new Date(msg.time);
    const gmst = gstime(date);
    const out = new Float64Array(satrecs.length * 3);
    for (let i = 0; i < satrecs.length; i++) {
      const rec = satrecs[i];
      let x = NaN,
        y = NaN,
        z = NaN;
      if (rec) {
        const pv = propagate(rec, date);
        if (pv && pv.position) {
          const p = eciToEcf(pv.position, gmst);
          x = p.x * 1000;
          y = p.y * 1000;
          z = p.z * 1000;
        }
      }
      out[i * 3] = x;
      out[i * 3 + 1] = y;
      out[i * 3 + 2] = z;
    }
    self.postMessage({ type: 'positions', id: msg.id, time: msg.time, positions: out }, [out.buffer]);
  }
};
