/** Mandatory footer shown on every screen of the application. */
export const FOOTER_TEXT = 'Powered by Pantheon Team @ 2026';

export function Footer() {
  return (
    <footer className="app-footer" role="contentinfo">
      {FOOTER_TEXT}
    </footer>
  );
}
