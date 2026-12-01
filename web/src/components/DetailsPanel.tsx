import { useEffect, useMemo, useState } from 'react';
import { api } from '../api';
import { ORBIT_COLORS } from '../lib/colors';
import { LOCALES, useI18n } from '../i18n';
import { compass, fmtDateTime, fmtDuration, fmtLat, fmtLon, fmtNumber, fmtTime } from '../lib/format';
import {
  apsides,
  elementAgeDays,
  geoState,
  isSunlit,
  lookAngles,
  orbitClass,
  periodMinutes,
  satrecFromOmm,
} from '../lib/orbit';
import type { Observer, PassesResponse, SatelliteDetail, SatelliteElements } from '../types';

interface Props {
  sat: SatelliteElements;
  simTime: Date;
  observer: Observer | null;
  follow: boolean;
  onFollow(v: boolean): void;
  onClose(): void;
  onJump(date: Date): void;
}

const PASS_DAYS = 3;
const MIN_EL = 10;

/** Live data, orbit parameters and pass predictions for the selected satellite. */
export function DetailsPanel({ sat, simTime, observer, follow, onFollow, onClose, onJump }: Props) {
  const { t, lang } = useI18n();
  const locale = LOCALES[lang];
  const rec = useMemo(() => satrecFromOmm(sat.omm), [sat.omm]);
  const [detail, setDetail] = useState<SatelliteDetail | null>(null);
  const [passes, setPasses] = useState<PassesResponse | null>(null);
  const [passError, setPassError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    setDetail(null);
    api.detail(sat.norad_id).then(setDetail).catch(() => setDetail(null));
  }, [sat.norad_id, sat.epoch]);

  // Passes are computed by the server (Skyfield) from the current sim hour.
  const passHour = Math.floor(simTime.getTime() / 3_600_000);
  useEffect(() => {
    setPasses(null);
    setPassError(null);
    if (!observer) return;
    const start = new Date(passHour * 3_600_000);
    api
      .passes(sat.norad_id, observer.latitude, observer.longitude, observer.altitudeM, start, PASS_DAYS, MIN_EL)
      .then(setPasses)
      .catch((e: Error) => setPassError(e.message));
  }, [sat.norad_id, sat.epoch, observer, passHour]);

  const state = rec ? geoState(rec, simTime) : null;
  const look = rec && observer ? lookAngles(rec, simTime, observer) : null;
  const sunlit = rec ? isSunlit(rec, simTime) : null;
  const aps = apsides(sat.omm);
  const cls = orbitClass(sat.omm);
  const age = elementAgeDays(sat.omm, simTime);

  const copyTle = async () => {
    if (!detail?.tle) return;
    await navigator.clipboard.writeText(`${sat.name}\n${detail.tle[0]}\n${detail.tle[1]}\n`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const row = (label: string, value: React.ReactNode) => (
    <div className="kv">
      <span>{label}</span>
      <b>{value}</b>
    </div>
  );

  return (
    <aside className="panel details" aria-label={sat.name}>
      <header className="panel-header">
        <span className="dot big" style={{ background: ORBIT_COLORS[cls] }} />
        <div className="title">
          <h2>{sat.name}</h2>
          <div className="muted small">
            NORAD {sat.norad_id}
            {sat.object_id ? ` · ${sat.object_id}` : ''}
            {sat.source === 'demo' && <span className="badge">{t('demo_badge')}</span>}
          </div>
        </div>
        <button className="icon" onClick={onClose} aria-label={t('close')} title={t('close')}>
          ✕
        </button>
      </header>
      <div className="panel-body">
        {sat.source === 'demo' && <p className="notice">{t('demo_notice')}</p>}
        <div className="actions">
          <button className={follow ? 'primary' : ''} onClick={() => onFollow(!follow)}>
            {follow ? t('unfollow') : t('follow')}
          </button>
          {detail?.tle && <button onClick={copyTle}>{copied ? t('copied') : t('copy_tle')}</button>}
        </div>

        <h4>{t('position_now')}</h4>
        {state ? (
          <>
            {row(t('latitude'), fmtLat(state.latitude, locale))}
            {row(t('longitude'), fmtLon(state.longitude, locale))}
            {row(t('altitude'), `${fmtNumber(state.altitudeKm, 1, locale)} km`)}
            {row(t('speed'), `${fmtNumber(state.speedKmS, 3, locale)} km/s`)}
            {sunlit !== null && row(t('illumination'), sunlit ? `☀ ${t('in_sunlight')}` : `● ${t('in_shadow')}`)}
          </>
        ) : (
          <p className="muted">{t('error')}: SGP4</p>
        )}

        {observer && look && (
          <>
            <h4>{t('from_location')}</h4>
            {row(t('azimuth'), `${fmtNumber(look.azimuthDeg, 1, locale)}° ${compass(look.azimuthDeg)}`)}
            {row(t('elevation'), `${fmtNumber(look.elevationDeg, 1, locale)}°`)}
            {row(t('range'), `${fmtNumber(look.rangeKm, 0, locale)} km`)}
            <div className={`horizon ${look.elevationDeg > 0 ? 'up' : 'down'}`}>
              {look.elevationDeg > 0 ? t('above_horizon') : t('below_horizon')}
            </div>
          </>
        )}

        <h4>{t('orbit_params')}</h4>
        {row(t('orbit_class'), cls)}
        {row(t('period'), `${fmtNumber(periodMinutes(sat.omm), 1, locale)} min`)}
        {row(t('apogee'), `${fmtNumber(aps.apogeeKm, 0, locale)} km`)}
        {row(t('perigee'), `${fmtNumber(aps.perigeeKm, 0, locale)} km`)}
        {row(t('inclination'), `${fmtNumber(sat.omm.INCLINATION, 2, locale)}°`)}
        {row(t('eccentricity'), fmtNumber(sat.omm.ECCENTRICITY, 5, locale))}
        {row(t('epoch'), fmtDateTime(sat.omm.EPOCH + 'Z', locale, false))}
        {row(t('element_age'), `${fmtNumber(age, 1, locale)} ${t('days')}`)}
        {sat.operator && row(t('operator'), sat.operator)}
        {(sat.country || detail?.country) && row(t('country'), sat.country ?? detail?.country)}
        {row(t('groups'), sat.groups.join(', '))}

        <h4>{t('passes')}</h4>
        {!observer && <p className="muted">{t('passes_need_location')}</p>}
        {observer && !passes && !passError && <p className="muted">{t('loading')}</p>}
        {passError && <p className="error">{passError}</p>}
        {passes && passes.passes.length === 0 && (
          <p className="muted">{t('no_passes', { el: MIN_EL, d: PASS_DAYS })}</p>
        )}
        {passes && passes.passes.length > 0 && (
          <table className="passes">
            <thead>
              <tr>
                <th>{t('rise')}</th>
                <th>{t('max')}</th>
                <th>{t('set')}</th>
                <th>{t('duration')}</th>
              </tr>
            </thead>
            <tbody>
              {passes.passes.map((ps, i) => {
                const target = ps.rise ?? ps.culmination ?? ps.set;
                return (
                  <tr
                    key={i}
                    onClick={() => target && onJump(new Date(target.time))}
                    title={t('go_to_pass')}
                    className="clickable"
                  >
                    <td>
                      {ps.rise ? (
                        <>
                          {fmtDateTime(ps.rise.time, locale, false)}
                          <small> {compass(ps.rise.azimuth_deg)}</small>
                        </>
                      ) : (
                        '…'
                      )}
                    </td>
                    <td>
                      {ps.max_elevation_deg !== null ? `${fmtNumber(ps.max_elevation_deg, 0, locale)}°` : '—'}
                    </td>
                    <td>
                      {ps.set ? (
                        <>
                          {fmtTime(ps.set.time, locale)}
                          <small> {compass(ps.set.azimuth_deg)}</small>
                        </>
                      ) : (
                        '…'
                      )}
                    </td>
                    <td>{fmtDuration(ps.duration_s)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </aside>
  );
}
