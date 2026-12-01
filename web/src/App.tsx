import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { api } from './api';
import { DataPanel } from './components/DataPanel';
import { DetailsPanel } from './components/DetailsPanel';
import { Footer } from './components/Footer';
import { LocationPanel } from './components/LocationPanel';
import { SatellitePanel } from './components/SatellitePanel';
import { SettingsPanel } from './components/SettingsPanel';
import { TimeBar } from './components/TimeBar';
import { GlobeView, type DisplayOptions, type GlobeHandle } from './globe/GlobeView';
import { detectLanguage, I18nProvider, LANGUAGES, makeT, type Lang } from './i18n';
import { ORBIT_COLORS } from './lib/colors';
import { desktop, detectDesktop, type DesktopInfo } from './lib/desktop';
import { usePersistentState } from './lib/format';
import type { FrontendConfig, Group, Observer, SatelliteElements, SatelliteSummary } from './types';

type Tab = 'satellites' | 'location' | 'data' | 'settings';
type Theme = 'light' | 'dark';

const DEFAULT_DISPLAY: DisplayOptions = { labels: false, lighting: true, orbit: true, track: true, footprint: true };

function initialSelection(): number | null {
  const id = Number(new URLSearchParams(location.search).get('sat'));
  return Number.isInteger(id) && id > 0 ? id : null;
}

function matches(s: SatelliteElements, q: string): boolean {
  return (
    s.name.toLowerCase().includes(q) ||
    String(s.norad_id).startsWith(q) ||
    (s.object_id ?? '').toLowerCase().includes(q) ||
    (s.operator ?? '').toLowerCase().includes(q)
  );
}

export default function App() {
  // ---- persisted preferences
  const [lang, setLang] = usePersistentState<Lang>('orbitrack.lang', detectLanguage);
  const [theme, setTheme] = usePersistentState<Theme>('orbitrack.theme', () =>
    window.matchMedia?.('(prefers-color-scheme: light)').matches ? 'light' : 'dark',
  );
  const [display, setDisplay] = usePersistentState<DisplayOptions>('orbitrack.display', DEFAULT_DISPLAY);
  const [observer, setObserver] = usePersistentState<Observer | null>('orbitrack.observer', null);
  const [savedGroups, setSavedGroups] = usePersistentState<string[] | null>('orbitrack.groups', null);

  // ---- server data
  const [config, setConfig] = useState<FrontendConfig | null>(null);
  const [fatal, setFatal] = useState<string | null>(null);
  const [groups, setGroups] = useState<Group[]>([]);
  const [operators, setOperators] = useState<{ operator: string; count: number }[]>([]);
  const [catalog, setCatalog] = useState<SatelliteElements[]>([]);
  const [extra, setExtra] = useState<SatelliteElements[]>([]);
  const [loading, setLoading] = useState(true);
  const [dataVersion, setDataVersion] = useState(0);

  // ---- UI state
  const [query, setQuery] = useState('');
  const [operator, setOperator] = useState('');
  const [otherMatches, setOtherMatches] = useState<SatelliteSummary[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(initialSelection);
  const [tab, setTab] = useState<Tab>('satellites');
  const [panelOpen, setPanelOpen] = useState(() => window.innerWidth > 720);
  const [pickMode, setPickMode] = useState(false);
  const [follow, setFollow] = useState(false);
  const [clock, setClock] = useState({ date: new Date(), multiplier: 1, live: true });
  const globe = useRef<GlobeHandle>(null);
  const [desktopInfo, setDesktopInfo] = useState<DesktopInfo | null>(null);
  const [globeError, setGlobeError] = useState<string | null>(null);
  // Set when a change comes from the Qt shell, so it is not echoed back.
  const fromHost = useRef({ theme: false, lang: false });
  const t = makeT(lang);

  // Desktop edition: adopt the shell's theme/language and listen for changes.
  useEffect(() => {
    detectDesktop().then((info) => {
      if (!info) return;
      setDesktopInfo(info);
      fromHost.current = { theme: true, lang: true };
      setTheme(info.theme);
      if (info.language in LANGUAGES) setLang(info.language as Lang);
      desktop.register({
        setTheme: (th) => {
          fromHost.current.theme = true;
          setTheme(th);
        },
        setLanguage: (l) => {
          if (!(l in LANGUAGES)) return;
          fromHost.current.lang = true;
          setLang(l as Lang);
        },
      });
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!desktopInfo) return;
    if (fromHost.current.theme) fromHost.current.theme = false;
    else desktop.reportTheme(theme);
  }, [theme, desktopInfo]);

  useEffect(() => {
    if (!desktopInfo) return;
    if (fromHost.current.lang) fromHost.current.lang = false;
    else desktop.reportLanguage(lang);
  }, [lang, desktopInfo]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  const reloadMeta = useCallback(async () => {
    const [g, o] = await Promise.all([api.groups(), api.operators()]);
    setGroups(g);
    setOperators(o);
  }, []);

  useEffect(() => {
    api
      .config()
      .then(setConfig)
      .catch((e: Error) => setFatal(e.message));
    reloadMeta().catch((e: Error) => setFatal(e.message));
  }, [reloadMeta]);

  // Groups shown on the globe: user choice, else server defaults.
  const activeGroups = useMemo(() => {
    const existing = new Set(groups.filter((g) => g.count > 0).map((g) => g.id));
    const wanted = savedGroups ?? config?.default_groups ?? [];
    const active = wanted.filter((g) => existing.has(g));
    if (active.length || savedGroups) return active;
    return [...existing].slice(0, 2);
  }, [groups, savedGroups, config]);

  const toggleGroup = (id: string) =>
    setSavedGroups(activeGroups.includes(id) ? activeGroups.filter((g) => g !== id) : [...activeGroups, id]);

  // Load element sets of the active groups.
  const activeKey = activeGroups.join(',');
  useEffect(() => {
    if (!groups.length) return;
    if (!activeGroups.length) {
      setCatalog([]);
      setLoading(false);
      return;
    }
    let cancelled = false;
    setLoading(true);
    api
      .elements(activeGroups)
      .then((sats) => !cancelled && setCatalog(sats))
      .catch((e: Error) => !cancelled && setFatal(e.message))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeKey, dataVersion, groups.length]);

  const all = useMemo(() => {
    const map = new Map<number, SatelliteElements>();
    for (const s of catalog) map.set(s.norad_id, s);
    for (const s of extra) if (!map.has(s.norad_id)) map.set(s.norad_id, s);
    return [...map.values()].sort((a, b) => a.name.localeCompare(b.name));
  }, [catalog, extra]);

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return all.filter((s) => (!operator || s.operator === operator) && (!q || matches(s, q)));
  }, [all, query, operator]);

  // Search the whole server catalog for matches outside the loaded groups.
  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      setOtherMatches([]);
      return;
    }
    const timer = setTimeout(() => {
      api
        .search(q, 20)
        .then((r) => {
          const loaded = new Set(all.map((s) => s.norad_id));
          setOtherMatches(r.items.filter((s) => !loaded.has(s.norad_id)));
        })
        .catch(() => setOtherMatches([]));
    }, 300);
    return () => clearTimeout(timer);
  }, [query, all]);

  const addSatellite = useCallback(async (id: number) => {
    const [sat] = await api.elements([], [id]);
    if (sat) setExtra((prev) => [...prev.filter((s) => s.norad_id !== id), sat]);
    return sat;
  }, []);

  // Selected satellite (also loads it if it came from the URL or another group).
  const selected = useMemo(() => all.find((s) => s.norad_id === selectedId) ?? null, [all, selectedId]);
  useEffect(() => {
    if (selectedId !== null && !selected && !loading) addSatellite(selectedId).catch(() => setSelectedId(null));
  }, [selectedId, selected, loading, addSatellite]);

  useEffect(() => {
    const url = new URL(location.href);
    if (selectedId) url.searchParams.set('sat', String(selectedId));
    else url.searchParams.delete('sat');
    history.replaceState(null, '', url);
    if (!selectedId) setFollow(false);
  }, [selectedId]);

  const onDataChanged = (added?: string) => {
    reloadMeta();
    if (added && !activeGroups.includes(added)) setSavedGroups([...activeGroups, added]);
    setDataVersion((v) => v + 1);
  };

  const onTime = useCallback((date: Date, multiplier: number, live: boolean) => {
    setClock({ date, multiplier, live });
  }, []);

  const jump = (date: Date) => {
    globe.current?.setTime(date);
    globe.current?.setMultiplier(clock.multiplier || 1);
  };

  const demo = all.some((s) => s.source === 'demo');

  if (fatal && !config) {
    return (
      <div className="fatal">
        <h1>Orbitrack</h1>
        <p>
          {t('error')}: {fatal}
        </p>
        <Footer />
      </div>
    );
  }
  if (!config)
    return (
      <div className="fatal">
        {t('loading')}
        <Footer />
      </div>
    );

  return (
    <I18nProvider lang={lang}>
      <div className="app">
        <GlobeView
          ref={globe}
          config={config}
          satellites={visible}
          selected={selected}
          observer={observer}
          display={display}
          follow={follow}
          pickMode={pickMode}
          onSelect={(id) => {
            setSelectedId(id);
            if (id !== null && window.innerWidth <= 720) setPanelOpen(false);
          }}
          onPickLocation={(lat, lon) => {
            setObserver({ latitude: lat, longitude: lon, altitudeM: 0, label: observer?.label });
            setPickMode(false);
          }}
          onTime={onTime}
          onError={(msg) => {
            setGlobeError(msg);
            if (desktopInfo) desktop.reportWebglError(msg);
            else detectDesktop().then((info) => info && desktop.reportWebglError(msg));
          }}
        />
        {globeError && (
          <div className="globe-error" role="alert">
            <b>{t('webgl_error')}</b>
            <p className="small">{globeError}</p>
          </div>
        )}

        <aside className={`panel main ${panelOpen ? '' : 'collapsed'}`}>
          <header className="panel-header brand">
            <img src="./favicon.svg" alt="" width={28} height={28} />
            <div className="title">
              <h1>Orbitrack</h1>
              <div className="muted small">{t('tagline')}</div>
            </div>
            <button
              className="icon"
              onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
              title={t('theme')}
              aria-label={t('theme')}
            >
              {theme === 'dark' ? '☀' : '☾'}
            </button>
            <button
              className="icon"
              onClick={() => setPanelOpen(!panelOpen)}
              aria-label="menu"
              aria-expanded={panelOpen}
            >
              {panelOpen ? '«' : '☰'}
            </button>
          </header>
          {panelOpen && (
            <>
              <nav className="tabs" role="tablist">
                {(['satellites', 'location', 'data', 'settings'] as Tab[]).map((k) => (
                  <button key={k} role="tab" aria-selected={tab === k} className={tab === k ? 'on' : ''} onClick={() => setTab(k)}>
                    {t(`tab_${k}` as const)}
                  </button>
                ))}
              </nav>
              {demo && tab === 'satellites' && <p className="notice small">{t('demo_notice')}</p>}
              {tab === 'satellites' && (
                <SatellitePanel
                  groups={groups}
                  selectedGroups={activeGroups}
                  onToggleGroup={toggleGroup}
                  query={query}
                  onQuery={setQuery}
                  operators={operators}
                  operator={operator}
                  onOperator={setOperator}
                  satellites={visible}
                  loading={loading}
                  selectedId={selectedId}
                  onSelect={setSelectedId}
                  otherMatches={otherMatches}
                  onAddOther={(s) => addSatellite(s.norad_id).then(() => setSelectedId(s.norad_id))}
                />
              )}
              {tab === 'location' && (
                <LocationPanel observer={observer} onChange={setObserver} pickMode={pickMode} onPickMode={setPickMode} />
              )}
              {tab === 'data' && (
                <DataPanel groups={groups} writeProtected={config.write_protected} onChanged={onDataChanged} />
              )}
              {tab === 'settings' && (
                <SettingsPanel
                  theme={theme}
                  onTheme={setTheme}
                  lang={lang}
                  onLang={setLang}
                  display={display}
                  onDisplay={setDisplay}
                  version={desktopInfo ? `${desktopInfo.version} (desktop)` : config.version}
                  dataDir={desktopInfo?.data_dir}
                />
              )}
            </>
          )}
        </aside>

        {selected && (
          <DetailsPanel
            sat={selected}
            simTime={clock.date}
            observer={observer}
            follow={follow}
            onFollow={setFollow}
            onClose={() => setSelectedId(null)}
            onJump={jump}
          />
        )}

        <TimeBar
          simTime={clock.date}
          multiplier={clock.multiplier}
          live={clock.live}
          onLive={() => globe.current?.goLive()}
          onMultiplier={(m) => globe.current?.setMultiplier(m)}
          onJump={jump}
        />

        <div className="legend" aria-label={t('legend')}>
          {Object.entries(ORBIT_COLORS).map(([k, c]) => (
            <span key={k}>
              <i style={{ background: c }} />
              {k}
            </span>
          ))}
        </div>
        <Footer />
      </div>
    </I18nProvider>
  );
}
