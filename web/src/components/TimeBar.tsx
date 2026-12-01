import { useState } from 'react';
import { LOCALES, useI18n } from '../i18n';
import { fmtDateTime, toLocalInput } from '../lib/format';

const SPEEDS = [-3600, -60, 1, 10, 60, 600, 3600];

/** "1×", "10×", "1 min/s", "1 h/s"; negative speeds run backwards (◀). */
function speedLabel(s: number): string {
  const a = Math.abs(s);
  const text = a >= 3600 ? `${a / 3600} h/s` : a >= 60 ? `${a / 60} min/s` : `${a}×`;
  return s < 0 ? `◀ ${text}` : text;
}

interface Props {
  simTime: Date;
  multiplier: number;
  live: boolean;
  onLive(): void;
  onMultiplier(m: number): void;
  onJump(date: Date): void;
}

/** Compact time controls complementing Cesium's animation/timeline widgets. */
export function TimeBar({ simTime, multiplier, live, onLive, onMultiplier, onJump }: Props) {
  const { t, lang } = useI18n();
  const [editing, setEditing] = useState(false);
  return (
    <div className="timebar">
      <button className={`live ${live ? 'on' : ''}`} onClick={onLive} title={t('live')}>
        ● {t('live')}
      </button>
      {editing ? (
        <input
          type="datetime-local"
          autoFocus
          defaultValue={toLocalInput(simTime)}
          onBlur={() => setEditing(false)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              const v = (e.target as HTMLInputElement).value;
              if (v) onJump(new Date(v));
              setEditing(false);
            }
            if (e.key === 'Escape') setEditing(false);
          }}
        />
      ) : (
        <button className="clock" onClick={() => setEditing(true)} title={t('jump_to')}>
          {fmtDateTime(simTime, LOCALES[lang])}
        </button>
      )}
      <div className="speeds" role="group" aria-label={t('speed_label')}>
        <button className={multiplier === 0 ? 'on' : ''} onClick={() => onMultiplier(0)} title={t('paused')}>
          ❚❚
        </button>
        {SPEEDS.map((s) => (
          <button key={s} className={multiplier === s ? 'on' : ''} onClick={() => onMultiplier(s)}>
            {speedLabel(s)}
          </button>
        ))}
      </div>
    </div>
  );
}
