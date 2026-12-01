/**
 * Main-thread facade over the propagation worker.
 *
 * Call `request(time)` as often as you like (e.g. every frame): requests are
 * coalesced so at most one propagation runs at a time and the newest time wins.
 */

import type { OMM } from '../types';

export type PositionsCallback = (positions: Float64Array, time: number) => void;

export class BulkPropagator {
  private worker: Worker;
  private busy = false;
  private pending: number | null = null;
  private seq = 0;
  private generation = 0;
  private lastTime = NaN;

  constructor(private onPositions: PositionsCallback) {
    this.worker = new Worker(new URL('./propagator.worker.ts', import.meta.url), { type: 'module' });
    this.worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.type === 'positions') {
        this.busy = false;
        // Ignore results computed for a previous satellite set.
        if (msg.id >> 20 === this.generation) this.onPositions(msg.positions, msg.time);
        if (this.pending !== null) {
          const t = this.pending;
          this.pending = null;
          this.send(t);
        }
      }
    };
  }

  /** Replace the set of satellites to propagate (order defines output order). */
  setElements(omms: OMM[]): void {
    this.generation = (this.generation + 1) & 0x7ff;
    this.lastTime = NaN;
    this.worker.postMessage({ type: 'init', omms });
  }

  /** Ask for positions at `time` (epoch ms). Cheap to call repeatedly. */
  request(time: number, force = false): void {
    if (!force && time === this.lastTime) return;
    this.lastTime = time;
    if (this.busy) {
      this.pending = time;
      return;
    }
    this.send(time);
  }

  private send(time: number) {
    this.busy = true;
    this.seq = (this.seq + 1) & 0xfffff;
    this.worker.postMessage({ type: 'propagate', time, id: (this.generation << 20) | this.seq });
  }

  dispose(): void {
    this.worker.terminate();
  }
}
