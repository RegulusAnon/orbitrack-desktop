import type { OrbitClass } from './orbit';

/** Point colours per orbit regime (also used by the legend and lists). */
export const ORBIT_COLORS: Record<OrbitClass, string> = {
  LEO: '#4fd1c5',
  MEO: '#f6e05e',
  GEO: '#f6ad55',
  HEO: '#f687b3',
};
