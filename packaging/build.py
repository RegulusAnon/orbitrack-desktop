#!/usr/bin/env python3
"""One-command build of Orbitrack Desktop.

    python packaging/build.py              # web UI + folder build + portable zip (+ installer if Inno Setup is found)
    python packaging/build.py --onefile    # also a single-file portable Orbitrack.exe
    python packaging/build.py --skip-web   # reuse an existing web/dist

Outputs go to ``release/``:

* ``Orbitrack-<ver>-windows-x64-setup.exe``   – installer (needs Inno Setup 6 / ``iscc``)
* ``Orbitrack-<ver>-windows-x64-portable.exe`` – single file (``--onefile``)
* ``Orbitrack-<ver>-windows-x64.zip``          – unzip and run ``Orbitrack.exe``

The same script works on Linux/macOS (producing native binaries) for testing.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from orbitrack_desktop import __version__  # noqa: E402

SPEC = ROOT / "packaging" / "orbitrack.spec"
RELEASE = ROOT / "release"
IS_WIN = sys.platform == "win32"


def run(cmd: list[str], cwd: Path = ROOT, env: dict | None = None) -> None:
    print(">", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True, env=env, shell=IS_WIN and cmd[0] in ("npm", "npx"))


def platform_tag() -> str:
    system = {"win32": "windows", "darwin": "macos"}.get(sys.platform, "linux")
    machine = platform.machine().lower()
    arch = "x64" if machine in ("amd64", "x86_64") else machine
    return f"{system}-{arch}"


def build_web() -> None:
    web = ROOT / "web"
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=web)
    run(["npm", "run", "build"], cwd=web)


def pyinstaller(onefile: bool) -> None:
    env = dict(os.environ, ORBITRACK_ONEFILE="1" if onefile else "0")
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", str(SPEC)], env=env)


def find_iscc() -> str | None:
    found = shutil.which("iscc")
    if found:
        return found
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
        if base and (Path(base) / "Inno Setup 6" / "ISCC.exe").exists():
            return str(Path(base) / "Inno Setup 6" / "ISCC.exe")
    return None


def main() -> None:
    # Windows consoles may use a legacy code page; never crash on output.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skip-web", action="store_true", help="do not rebuild web/dist")
    parser.add_argument("--onefile", action="store_true", help="also build a single-file executable")
    parser.add_argument("--no-installer", action="store_true", help="skip the Inno Setup installer")
    args = parser.parse_args()

    if not args.skip_web or not (ROOT / "web" / "dist" / "index.html").exists():
        build_web()
    RELEASE.mkdir(exist_ok=True)
    base = f"Orbitrack-{__version__}-{platform_tag()}"
    exe_suffix = ".exe" if IS_WIN else ""

    # 1. Folder build (fast start-up) -> zip
    pyinstaller(onefile=False)
    folder = ROOT / "dist" / "Orbitrack"
    archive = shutil.make_archive(str(RELEASE / base), "zip", folder.parent, folder.name)
    print("OK:", archive)

    # 2. Installer from the folder build
    iscc = find_iscc() if IS_WIN and not args.no_installer else None
    if iscc:
        run(
            [
                iscc,
                f"/DAppVersion={__version__}",
                f"/DOutputBase={base}-setup",
                f"/DOutputDir={RELEASE}",
                str(ROOT / "packaging" / "installer.iss"),
            ]
        )
        print("OK:", RELEASE / f"{base}-setup.exe")
    elif IS_WIN and not args.no_installer:
        print("! Inno Setup 6 not found - installer skipped (https://jrsoftware.org/isinfo.php)")

    # 3. Single-file portable executable
    if args.onefile:
        pyinstaller(onefile=True)
        target = RELEASE / f"{base}-portable{exe_suffix}"
        shutil.copy2(ROOT / "dist" / f"Orbitrack{exe_suffix}", target)
        print("OK:", target)

    print("\nDone. Artifacts in", RELEASE)


if __name__ == "__main__":
    main()
