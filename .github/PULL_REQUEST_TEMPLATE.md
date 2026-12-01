## What does this change?

<!-- A short description and the motivation. Link related issues: Fixes #123 -->

## Checklist

- [ ] `ruff check` and `pytest` pass
- [ ] `npm run typecheck`, `npm test` and `npm run build` pass in `web/`
- [ ] New text is translated into all five languages (web: `web/src/i18n`, Qt: `src/orbitrack_desktop/ui/i18n.py`)
- [ ] Every new window/dialog shows the footer (`FooterDialog` / `Footer`)
- [ ] Tested the packaged app (`python packaging/build.py`) if packaging or startup changed
