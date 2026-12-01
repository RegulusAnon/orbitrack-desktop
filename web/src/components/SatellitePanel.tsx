import { useMemo } from 'react';
import { ORBIT_COLORS } from '../lib/colors';
import { useI18n } from '../i18n';
import { orbitClass } from '../lib/orbit';
import type { Group, SatelliteElements, SatelliteSummary } from '../types';

const MAX_LIST = 300;

interface Props {
  groups: Group[];
  selectedGroups: string[];
  onToggleGroup(id: string): void;
  query: string;
  onQuery(q: string): void;
  operators: { operator: string; count: number }[];
  operator: string;
  onOperator(op: string): void;
  satellites: SatelliteElements[];
  loading: boolean;
  selectedId: number | null;
  onSelect(id: number): void;
  otherMatches: SatelliteSummary[];
  onAddOther(sat: SatelliteSummary): void;
}

/** Search box, group/operator filters and the list of visible satellites. */
export function SatellitePanel(p: Props) {
  const { t } = useI18n();
  const byCategory = useMemo(() => {
    const map = new Map<string, Group[]>();
    for (const g of p.groups) {
      if (g.count === 0) continue;
      map.set(g.category, [...(map.get(g.category) ?? []), g]);
    }
    return [...map.entries()];
  }, [p.groups]);

  const list = p.satellites.slice(0, MAX_LIST);

  return (
    <div className="panel-body">
      <input
        className="search"
        type="search"
        value={p.query}
        placeholder={t('search_placeholder')}
        onChange={(e) => p.onQuery(e.target.value)}
        aria-label={t('search_placeholder')}
      />

      <details className="filters" open>
        <summary>{t('groups')}</summary>
        {byCategory.map(([category, groups]) => (
          <div key={category} className="chip-row">
            <span className="chip-cat">{category}</span>
            {groups.map((g) => (
              <button
                key={g.id}
                className={`chip ${p.selectedGroups.includes(g.id) ? 'on' : ''}`}
                onClick={() => p.onToggleGroup(g.id)}
                title={g.last_error ?? g.id}
                aria-pressed={p.selectedGroups.includes(g.id)}
              >
                {g.label} <small>{g.count}</small>
              </button>
            ))}
          </div>
        ))}
        <label className="field">
          <span>{t('operator')}</span>
          <select value={p.operator} onChange={(e) => p.onOperator(e.target.value)}>
            <option value="">{t('all_operators')}</option>
            {p.operators.map((o) => (
              <option key={o.operator} value={o.operator}>
                {o.operator} ({o.count})
              </option>
            ))}
          </select>
        </label>
      </details>

      <div className="muted small">
        {p.loading ? t('loading') : t('satellites_shown', { n: p.satellites.length.toLocaleString() })}
      </div>

      <ul className="sat-list" role="listbox">
        {list.map((s) => (
          <li
            key={s.norad_id}
            role="option"
            aria-selected={s.norad_id === p.selectedId}
            className={s.norad_id === p.selectedId ? 'active' : ''}
            onClick={() => p.onSelect(s.norad_id)}
          >
            <span className="dot" style={{ background: ORBIT_COLORS[orbitClass(s.omm)] }} />
            <span className="sat-name">{s.name}</span>
            {s.source === 'demo' && <span className="badge">{t('demo_badge')}</span>}
            <span className="sat-id">{s.norad_id}</span>
          </li>
        ))}
        {!p.loading && list.length === 0 && <li className="muted">{t('no_results')}</li>}
      </ul>
      {p.satellites.length > MAX_LIST && <div className="muted small">{t('list_truncated', { n: MAX_LIST })}</div>}

      {p.otherMatches.length > 0 && (
        <>
          <h4>{t('other_results')}</h4>
          <ul className="sat-list">
            {p.otherMatches.map((s) => (
              <li key={s.norad_id} onClick={() => p.onAddOther(s)}>
                <span className="dot" />
                <span className="sat-name">{s.name}</span>
                <span className="sat-id">{s.norad_id}</span>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
