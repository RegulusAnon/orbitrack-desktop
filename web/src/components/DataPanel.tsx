import { useEffect, useState } from 'react';
import { api, ApiError, getAdminToken, setAdminToken } from '../api';
import { LOCALES, useI18n } from '../i18n';
import { fmtDateTime } from '../lib/format';
import type { CatalogGroup, Group } from '../types';

interface Props {
  groups: Group[];
  writeProtected: boolean;
  onChanged(addedGroup?: string): void;
}

/** Import CelesTrak groups, upload TLE/OMM files and manage cached groups. */
export function DataPanel({ groups, writeProtected, onChanged }: Props) {
  const { t, lang } = useI18n();
  const [catalog, setCatalog] = useState<CatalogGroup[]>([]);
  const [importId, setImportId] = useState('');
  const [text, setText] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [groupName, setGroupName] = useState('custom');
  const [strict, setStrict] = useState(true);
  const [token, setToken] = useState(getAdminToken());
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);

  useEffect(() => {
    api.catalog().then(setCatalog).catch(() => setCatalog([]));
  }, []);

  const run = async (fn: () => Promise<string | void>, added?: string) => {
    setBusy(true);
    setMessage(null);
    try {
      const msg = await fn();
      if (msg) setMessage({ ok: true, text: msg });
      onChanged(added);
    } catch (e) {
      const err = e as ApiError;
      setMessage({ ok: false, text: `${t('error')} ${err.status ?? ''}: ${err.message}` });
    } finally {
      setBusy(false);
    }
  };

  const doImport = () =>
    importId &&
    run(async () => {
      const r = await api.importGroup(importId.trim());
      return t('imported', { n: r.imported, g: r.group });
    }, importId.trim());

  const doUpload = () =>
    run(async () => {
      const r = await api.upload({ text: file ? undefined : text, file: file ?? undefined, group: groupName, strict });
      setText('');
      setFile(null);
      return t('imported', { n: r.imported, g: r.group });
    }, groupName);

  return (
    <div className="panel-body">
      {writeProtected && (
        <label className="field">
          <span>{t('admin_token')}</span>
          <input
            type="password"
            value={token}
            onChange={(e) => {
              setToken(e.target.value);
              setAdminToken(e.target.value);
            }}
          />
          <small className="muted">{t('admin_token_hint')}</small>
        </label>
      )}

      <h3>{t('import_title')}</h3>
      <p className="muted small">{t('import_hint')}</p>
      <div className="row">
        <input
          list="celestrak-groups"
          value={importId}
          onChange={(e) => setImportId(e.target.value)}
          placeholder="oneweb, gps-ops, geo…"
        />
        <datalist id="celestrak-groups">
          {catalog.map((g) => (
            <option key={g.id} value={g.id}>
              {g.label}
            </option>
          ))}
        </datalist>
        <button className="primary" disabled={busy || !importId} onClick={doImport}>
          {t('import')}
        </button>
      </div>

      <h3>{t('upload_title')}</h3>
      <p className="muted small">{t('upload_hint')}</p>
      <textarea
        rows={6}
        value={text}
        onChange={(e) => setText(e.target.value)}
        spellCheck={false}
        placeholder={'ISS (ZARYA)\n1 25544U 98067A   …\n2 25544  51.64…'}
        disabled={!!file}
      />
      <div className="row">
        <label className="file-btn">
          {t('choose_file')}
          <input
            type="file"
            accept=".txt,.tle,.3le,.json,.csv"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
        </label>
        <span className="muted small ellipsis">{file?.name}</span>
      </div>
      <div className="row">
        <label className="field grow">
          <span>{t('group_name')}</span>
          <input value={groupName} onChange={(e) => setGroupName(e.target.value)} />
        </label>
      </div>
      <label className="check">
        <input type="checkbox" checked={strict} onChange={(e) => setStrict(e.target.checked)} />
        {t('strict_checksums')}
      </label>
      <button className="primary" disabled={busy || (!text && !file) || !groupName} onClick={doUpload}>
        {t('upload')}
      </button>

      {message && <p className={message.ok ? 'success' : 'error'}>{message.text}</p>}

      <h3>{t('cached_groups')}</h3>
      <table className="groups">
        <tbody>
          {groups.map((g) => (
            <tr key={g.id}>
              <td>
                <b>{g.label}</b>
                <div className="muted small">
                  {g.id} · {g.count} · {t('updated')}:{' '}
                  {g.last_fetch ? fmtDateTime(g.last_fetch, LOCALES[lang], false) : t('never')}
                </div>
                {g.last_error && <div className="error small">{g.last_error}</div>}
              </td>
              <td className="nowrap">
                {g.kind === 'celestrak' && (
                  <button className="small" disabled={busy} onClick={() => run(() => api.refreshGroup(g.id).then(() => undefined))}>
                    ↻
                  </button>
                )}
                {g.kind === 'custom' && (
                  <button
                    className="small"
                    disabled={busy}
                    title={t('delete')}
                    onClick={() =>
                      window.confirm(t('confirm_delete', { g: g.id })) && run(() => api.deleteGroup(g.id))
                    }
                  >
                    🗑
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
