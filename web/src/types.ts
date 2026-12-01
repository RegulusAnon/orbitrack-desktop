/** Types shared with the Orbitrack REST API (see backend/app/schemas.py). */

export type OMM = {
  OBJECT_NAME: string;
  OBJECT_ID: string;
  EPOCH: string;
  MEAN_MOTION: number;
  ECCENTRICITY: number;
  INCLINATION: number;
  RA_OF_ASC_NODE: number;
  ARG_OF_PERICENTER: number;
  MEAN_ANOMALY: number;
  NORAD_CAT_ID: number;
  BSTAR: number;
  MEAN_MOTION_DOT: number;
  MEAN_MOTION_DDOT: number;
  ELEMENT_SET_NO: number;
  [key: string]: unknown;
};

export interface SatelliteSummary {
  norad_id: number;
  name: string;
  object_id: string | null;
  epoch: string;
  operator: string | null;
  country: string | null;
  object_type: string | null;
  launch_date: string | null;
  source: 'celestrak' | 'custom' | 'demo' | string;
  groups: string[];
}

export interface SatelliteElements extends SatelliteSummary {
  omm: OMM;
}

export interface OrbitInfo {
  period_minutes: number;
  semi_major_axis_km: number;
  apogee_km: number;
  perigee_km: number;
  inclination_deg: number;
  eccentricity: number;
  orbit_class: string;
  mean_motion_rev_day: number;
  element_age_days: number;
}

export interface SatelliteDetail extends SatelliteElements {
  orbit: OrbitInfo;
  tle: string[] | null;
}

export interface Group {
  id: string;
  label: string;
  category: string;
  kind: 'celestrak' | 'custom' | 'demo' | string;
  auto_refresh: boolean;
  last_fetch: string | null;
  last_error: string | null;
  count: number;
}

export interface CatalogGroup {
  id: string;
  label: string;
  category: string;
}

export interface PassPoint {
  time: string;
  elevation_deg: number;
  azimuth_deg: number;
  range_km: number;
}

export interface Pass {
  rise: PassPoint | null;
  culmination: PassPoint | null;
  set: PassPoint | null;
  max_elevation_deg: number | null;
  duration_s: number | null;
}

export interface PassesResponse {
  norad_id: number;
  name: string;
  start: string;
  days: number;
  min_elevation_deg: number;
  passes: Pass[];
}

export interface FrontendConfig {
  imagery_provider: 'naturalearth' | 'osm' | 'custom' | 'ion' | string;
  imagery_url: string;
  imagery_credit: string;
  cesium_ion_token: string;
  default_groups: string[];
  write_protected: boolean;
  version: string;
}

export interface Observer {
  latitude: number;
  longitude: number;
  altitudeM: number;
  label?: string;
}
