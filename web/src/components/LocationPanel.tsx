import { useEffect, useState } from 'react';
import { useI18n } from '../i18n';
import type { Observer } from '../types';

interface Props {
  observer: Observer | null;
  onChange(o: Observer | null): void;
  pickMode: boolean;
  onPickMode(v: boolean): void;
}

/** Observer location: browser geolocation, click on globe, or manual entry. */
export function LocationPanel({ observer, onChange, pickMode, onPickMode }: Props) {
  const { t } = useI18n();
  const [lat, setLat] = useState('');
  const [lon, setLon] = useState('');
  const [alt, setAlt] = useState('0');
  const [label, setLabel] = useState('');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLat(observer ? observer.latitude.toFixed(5) : '');
    setLon(observer ? observer.longitude.toFixed(5) : '');
    setAlt(observer ? String(Math.round(observer.altitudeM)) : '0');
    setLabel(observer?.label ?? '');
  }, [observer]);

  const save = () => {
    const la = Number(lat.replace(',', '.'));
    const lo = Number(lon.replace(',', '.'));
    const al = Number(alt.replace(',', '.')) || 0;
    if (!Number.isFinite(la) || !Number.isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) {
      setError('lat ∈ [-90, 90], lon ∈ [-180, 180]');
      return;
    }
    setError(null);
    onChange({ latitude: la, longitude: lo, altitudeM: al, label: label || undefined });
  };

  const useGps = () => {
    setError(null);
    if (!navigator.geolocation) {
      setError(t('geolocation_error'));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) =>
        onChange({
          latitude: pos.coords.latitude,
          longitude: pos.coords.longitude,
          altitudeM: pos.coords.altitude ?? 0,
          label: label || undefined,
        }),
      () => setError(t('geolocation_error')),
      { enableHighAccuracy: false, timeout: 15000 },
    );
  };

  return (
    <div className="panel-body">
      <h3>{t('location_title')}</h3>
      <p className="muted small">{t('location_hint')}</p>
      <div className="actions">
        <button onClick={useGps}>📍 {t('use_gps')}</button>
        <button className={pickMode ? 'primary' : ''} onClick={() => onPickMode(!pickMode)}>
          🌐 {t('pick_on_globe')}
        </button>
      </div>
      {pickMode && <p className="notice">{t('pick_hint')}</p>}
      <div className="grid2">
        <label className="field">
          <span>{t('latitude')} (°)</span>
          <input inputMode="decimal" value={lat} onChange={(e) => setLat(e.target.value)} placeholder="-23.5505" />
        </label>
        <label className="field">
          <span>{t('longitude')} (°)</span>
          <input inputMode="decimal" value={lon} onChange={(e) => setLon(e.target.value)} placeholder="-46.6333" />
        </label>
        <label className="field">
          <span>{t('altitude_m')}</span>
          <input inputMode="decimal" value={alt} onChange={(e) => setAlt(e.target.value)} />
        </label>
        <label className="field">
          <span>{t('name')}</span>
          <input value={label} onChange={(e) => setLabel(e.target.value)} placeholder="São Paulo" />
        </label>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="actions">
        <button className="primary" onClick={save}>
          {t('save')}
        </button>
        {observer && <button onClick={() => onChange(null)}>{t('clear')}</button>}
      </div>
    </div>
  );
}
