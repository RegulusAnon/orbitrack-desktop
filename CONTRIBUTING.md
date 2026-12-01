# Contributing to Orbitrack Desktop

Thank you for helping! Issues and pull requests may be written in **English, Português, Español, Français or Русский**.

> 🇧🇷 Contribuições são bem-vindas — pode escrever em português.
> 🇪🇸 Las contribuciones son bienvenidas — puede escribir en español.
> 🇫🇷 Les contributions sont les bienvenues — vous pouvez écrire en français.
> 🇷🇺 Мы рады вашему участию — можно писать по-русски.

## Set up

Requirements: Python 3.11–3.13, Node.js 20+, Git (Windows recommended; Linux/macOS work for development).

```bash
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop --debug
```

## Before opening a pull request

```bash
ruff check src tests packaging scripts && ruff format --check src tests
pytest                                       # QT_QPA_PLATFORM=offscreen on headless machines
cd web && npm run typecheck && npm test && npm run build
python packaging/build.py --skip-web         # if you touched packaging or start-up
dist/Orbitrack/Orbitrack --self-test         # Windows: dist\Orbitrack\Orbitrack.exe --self-test
```

CI runs all of this on Linux and Windows and builds the `.exe`.

## Rules of the house

- **Footer**: every window must show `Powered by Pantheon Team @ 2026`. Derive dialogs from `FooterDialog`, use `message()`/`confirm()` instead of `QMessageBox`, and keep `<Footer />` in every web screen.
- **Translations**: new text goes into all five languages — Qt: `src/orbitrack_desktop/ui/i18n.py`; web: `web/src/i18n/index.tsx`; docs: the five `README.*.md` when relevant.
- **Threads**: the engine runs in a background thread. Never touch Qt widgets from it; emit a `Signal` instead (see `MainWindow.themeFromWeb`).
- **Engine changes** (`src/orbitrack_core`) should stay compatible with the [web edition](https://github.com/RegulusAnon/orbitrack); consider sending them there too.
- **Python**: type hints, docstrings, `ruff format` (line length 120). **TypeScript**: strict mode, pure maths in `web/src/lib`.
- **Tests** for behaviour changes; never call the real CelesTrak in tests (use the mock in `tests/conftest.py`).
- **Data etiquette**: respect the [CelesTrak usage policy](https://celestrak.org/usage-policy.php) – do not lower the 2-hour minimum refresh interval.
- By contributing you agree to license your work under the MIT License.

## Releasing (maintainers)

1. Bump the version in `src/orbitrack_desktop/__init__.py`, `pyproject.toml`, `web/package.json` and `CHANGELOG.md`.
2. `git tag v1.2.3 && git push origin v1.2.3` – the *Release* workflow builds, self-tests and publishes the installer, portable `.exe`, ZIP and `SHA256SUMS.txt`.
