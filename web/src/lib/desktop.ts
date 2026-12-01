/**
 * Integration with the Orbitrack Desktop shell (Qt).
 *
 * The desktop edition serves this UI from its embedded server and exposes
 * `/api/v1/desktop/*`. The UI detects it at startup, takes the theme and
 * language chosen in the native menus, and reports changes back so native
 * dialogs stay in sync. In the web edition `/desktop/info` returns 404 and
 * everything here is a no-op.
 */

export interface DesktopInfo {
  edition: 'desktop';
  version: string;
  theme: 'light' | 'dark';
  language: string;
  footer: string;
  data_dir: string;
}

export interface DesktopHooks {
  setTheme(theme: 'light' | 'dark'): void;
  setLanguage(language: string): void;
}

declare global {
  interface Window {
    /** Called by the Qt shell (QWebEnginePage.runJavaScript). */
    orbitrackDesktop?: DesktopHooks;
  }
}

export async function detectDesktop(): Promise<DesktopInfo | null> {
  try {
    const res = await fetch('./api/v1/desktop/info');
    if (!res.ok) return null;
    const info = await res.json();
    return info?.edition === 'desktop' ? (info as DesktopInfo) : null;
  } catch {
    return null;
  }
}

function post(path: string, body: unknown): void {
  fetch(`./api/v1/desktop/${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).catch(() => undefined);
}

export const desktop = {
  reportTheme: (theme: 'light' | 'dark') => post('theme', { theme }),
  reportLanguage: (language: string) => post('language', { language }),
  reportWebglError: (message: string) => post('webgl-error', { message }),
  register(hooks: DesktopHooks) {
    window.orbitrackDesktop = hooks;
  },
};
