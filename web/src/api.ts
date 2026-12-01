/** Thin typed client for the Orbitrack REST API. */

import type {
  CatalogGroup,
  FrontendConfig,
  Group,
  PassesResponse,
  SatelliteDetail,
  SatelliteElements,
  SatelliteSummary,
} from './types';

const BASE = './api/v1';
const TOKEN_KEY = 'orbitrack.adminToken';

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export function getAdminToken(): string {
  try {
    return sessionStorage.getItem(TOKEN_KEY) ?? '';
  } catch {
    return '';
  }
}

export function setAdminToken(token: string): void {
  try {
    sessionStorage.setItem(TOKEN_KEY, token);
  } catch {
    /* storage unavailable */
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getAdminToken();
  if (token && init.method && init.method !== 'GET') headers.set('Authorization', `Bearer ${token}`);
  const res = await fetch(`${BASE}${path}`, { ...init, headers });
  if (!res.ok) {
    let message = res.statusText;
    try {
      const body = await res.json();
      message = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail ?? body);
    } catch {
      /* not JSON */
    }
    throw new ApiError(res.status, message);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}

const qs = (params: Record<string, string | number | undefined | null>) => {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== '') p.set(k, String(v));
  const s = p.toString();
  return s ? `?${s}` : '';
};

export const api = {
  config: () => request<FrontendConfig>('/config'),
  groups: () => request<Group[]>('/groups'),
  catalog: () => request<CatalogGroup[]>('/groups/catalog'),
  operators: () => request<{ operator: string; count: number }[]>('/operators'),

  elements: (groups: string[], ids?: number[]) =>
    request<SatelliteElements[]>(
      `/satellites/elements${qs({ group: groups.join(',') || undefined, ids: ids?.join(',') })}`,
    ),

  search: (q: string, limit = 25) =>
    request<{ total: number; items: SatelliteSummary[] }>(`/satellites${qs({ q, limit })}`),

  detail: (id: number) => request<SatelliteDetail>(`/satellites/${id}`),

  passes: (id: number, lat: number, lon: number, altM: number, start: Date, days = 3, minEl = 10) =>
    request<PassesResponse>(
      `/satellites/${id}/passes${qs({
        lat,
        lon,
        alt_m: altM,
        start: start.toISOString(),
        days,
        min_elevation: minEl,
      })}`,
    ),

  importGroup: (group: string, autoRefresh = true) =>
    request<{ group: string; imported: number }>('/groups/import', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ group, auto_refresh: autoRefresh }),
    }),

  refreshGroup: (group: string) =>
    request<{ group: string; imported: number }>(`/groups/${encodeURIComponent(group)}/refresh`, {
      method: 'POST',
    }),

  deleteGroup: (group: string) => request<void>(`/groups/${encodeURIComponent(group)}`, { method: 'DELETE' }),

  upload: (data: { text?: string; file?: File; group: string; label?: string; strict?: boolean }) => {
    const form = new FormData();
    if (data.file) form.set('file', data.file);
    if (data.text) form.set('text', data.text);
    form.set('group', data.group);
    if (data.label) form.set('label', data.label);
    form.set('strict', String(data.strict ?? true));
    return request<{ group: string; imported: number; format: string }>('/elements', {
      method: 'POST',
      body: form,
    });
  },
};
