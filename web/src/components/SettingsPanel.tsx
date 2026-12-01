import type { DisplayOptions } from '../globe/GlobeView';
import { LANGUAGES, useI18n, type Lang } from '../i18n';

interface Props {
  theme: 'light' | 'dark';
  onTheme(t: 'light' | 'dark'): void;
  lang: Lang;
  onLang(l: Lang): void;
  display: DisplayOptions;
  onDisplay(d: DisplayOptions): void;
  version: string;
  dataDir?: string;
}

export function SettingsPanel({ theme, onTheme, lang, onLang, display, onDisplay, version, dataDir }: Props) {
  const { t } = useI18n();
  const toggle = (key: keyof DisplayOptions, label: string) => (
    <label className="check">
      <input type="checkbox" checked={display[key]} onChange={(e) => onDisplay({ ...display, [key]: e.target.checked })} />
      {label}
    </label>
  );
  return (
    <div className="panel-body">
      <label className="field">
        <span>{t('language')}</span>
        <select value={lang} onChange={(e) => onLang(e.target.value as Lang)}>
          {Object.entries(LANGUAGES).map(([code, l]) => (
            <option key={code} value={code}>
              {l.name}
            </option>
          ))}
        </select>
      </label>
      <label className="field">
        <span>{t('theme')}</span>
        <select value={theme} onChange={(e) => onTheme(e.target.value as 'light' | 'dark')}>
          <option value="dark">{t('dark')}</option>
          <option value="light">{t('light')}</option>
        </select>
      </label>
      {toggle('labels', t('labels'))}
      {toggle('lighting', t('lighting'))}
      {toggle('orbit', t('show_orbit'))}
      {toggle('track', t('show_track'))}
      {toggle('footprint', t('show_footprint'))}
      <hr />
      <p className="small">
        <a href="./docs" target="_blank" rel="noreferrer">
          {t('api_docs')} ↗
        </a>
        <br />
        <a href="https://github.com/RegulusAnon/orbitrack-desktop" target="_blank" rel="noreferrer">
          {t('source_code')} ↗
        </a>
      </p>
      <p className="muted small">
        {t('data_source')}
        <br />
        Orbitrack v{version} · MIT
        {dataDir && (
          <>
            <br />
            {t('data_folder')}: <code>{dataDir}</code>
          </>
        )}
      </p>
    </div>
  );
}
