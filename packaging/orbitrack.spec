# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Orbitrack Desktop.

Build with ``python packaging/build.py`` (recommended) or directly::

    pyinstaller --noconfirm packaging/orbitrack.spec               # folder build (dist/Orbitrack/)
    set ORBITRACK_ONEFILE=1 && pyinstaller packaging/orbitrack.spec  # single Orbitrack.exe

The web UI must be built first (``web/dist``).
"""

import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parent  # noqa: F821 (SPECPATH is injected by PyInstaller)
sys.path.insert(0, str(ROOT / "src"))
from orbitrack_desktop import __version__  # noqa: E402

ONEFILE = os.environ.get("ORBITRACK_ONEFILE") == "1"
NAME = "Orbitrack"
WEB_DIST = ROOT / "web" / "dist"
if not (WEB_DIST / "index.html").exists():
    raise SystemExit("web/dist is missing: run 'npm ci && npm run build' in web/ first (or packaging/build.py)")

datas = [
    (str(WEB_DIST), "web"),
    (str(ROOT / "src" / "orbitrack_core" / "data" / "demo_catalog.json"), "orbitrack_core/data"),
    (str(ROOT / "packaging" / "assets" / "orbitrack.ico"), "assets"),
    (str(ROOT / "packaging" / "assets" / "orbitrack.png"), "assets"),
    (str(ROOT / "LICENSE"), "."),
]
datas += collect_data_files("skyfield")  # leap-second tables etc. (offline timescale)

hiddenimports = (
    collect_submodules("uvicorn")
    + collect_submodules("orbitrack_core")
    + collect_submodules("orbitrack_desktop")
    + ["multipart", "python_multipart", "h11"]
)

excludes = [
    "tkinter",
    "matplotlib",
    "IPython",
    "pytest",
    "PIL",
    "yaml",
    "uvloop",
    "httptools",
    "watchfiles",
    "websockets",
    "PySide6.Qt3DCore",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
    "PySide6.QtMultimedia",
    "PySide6.QtBluetooth",
    "PySide6.QtSerialPort",
    "PySide6.QtSensors",
    "PySide6.QtDesigner",
]

# Windows file properties (Explorer > Properties > Details)
version_file = None
if sys.platform == "win32":
    from PyInstaller.utils.win32 import versioninfo as vi

    parts = tuple(int(p) for p in __version__.split(".")) + (0,)
    version_file = vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=parts[:4], prodvers=parts[:4]),
        kids=[
            vi.StringFileInfo([
                vi.StringTable("040904B0", [
                    vi.StringStruct("CompanyName", "Pantheon Team"),
                    vi.StringStruct("FileDescription", "Orbitrack – real-time satellite tracker"),
                    vi.StringStruct("FileVersion", __version__),
                    vi.StringStruct("InternalName", NAME),
                    vi.StringStruct("LegalCopyright", "MIT License – Powered by Pantheon Team @ 2026"),
                    vi.StringStruct("OriginalFilename", f"{NAME}.exe"),
                    vi.StringStruct("ProductName", "Orbitrack Desktop"),
                    vi.StringStruct("ProductVersion", __version__),
                ])
            ]),
            vi.VarFileInfo([vi.VarStruct("Translation", [1033, 1200])]),
        ],
    )

a = Analysis(
    [str(ROOT / "packaging" / "launcher.py")],
    pathex=[str(ROOT / "src")],
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=excludes,
    noarchive=False,
)

# --- Trim Qt -------------------------------------------------------------------
# PySide6's hooks pull in the whole QML ecosystem (Qt Quick 3D, Charts,
# Multimedia…) because Qt WebEngine links against Qt Quick. The app only needs
# Qt Widgets + WebEngine, so drop the rest (≈ 40 % smaller). Libraries needed
# by WebEngine itself (Quick, Qml, QmlModels, Positioning, WebChannel…) stay.
import re  # noqa: E402

UNUSED_QT = re.compile(
    r"Qt6?(3D|Quick3D|Charts|DataVisualization|Graphs|Multimedia|Location|Labs|QuickControls2|"
    r"QuickDialogs2|QuickTemplates2|QuickLayouts|QuickParticles|QuickShapes|QuickTest|QuickTimeline|"
    r"QuickEffects|QuickVectorImage|VirtualKeyboard|ShaderTools|Pdf|RemoteObjects|Scxml|StateMachine|"
    r"Sensors|SerialPort|SerialBus|Bluetooth|Nfc|TextToSpeech|WebSockets|WebView|HttpServer|SpatialAudio|"
    r"Designer|Help|UiTools|Test|Sql|QmlLocalStorage|QmlXmlListModel|QmlNetwork|QmlCore|QmlDesignSupport|"
    r"Protobuf|Grpc)",
    re.IGNORECASE,
)
KEEP_LOCALES = {"en-US", "en-GB", "pt-BR", "pt-PT", "es", "es-419", "fr", "ru"}


def keep(dest: str) -> bool:
    d = dest.replace("\\", "/")
    name = d.rsplit("/", 1)[-1]
    if "PySide6/" in d and ("/qml/" in d or d.endswith("/qml") or "/qmltooling/" in d):
        return False
    if "PySide6/" in d and UNUSED_QT.search(name):
        return False
    if "/translations/qtwebengine_locales/" in d:
        return name.removesuffix(".pak") in KEEP_LOCALES
    if "/translations/" in d and name.endswith(".qm"):
        lang = name.rsplit("_", 1)[-1].removesuffix(".qm")
        return lang in ("en", "pt", "pt_BR", "BR", "es", "fr", "ru")
    return True


a.binaries = [entry for entry in a.binaries if keep(entry[0])]
a.datas = [entry for entry in a.datas if keep(entry[0])]

pyz = PYZ(a.pure)

exe_options = dict(
    name=NAME,
    icon=str(ROOT / "packaging" / "assets" / "orbitrack.ico"),
    console=False,  # GUI app: no console window
    version=version_file,
    upx=False,  # UPX breaks Qt WebEngine and triggers antivirus false positives
)

if ONEFILE:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], runtime_tmpdir=None, **exe_options)
else:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, **exe_options)
    coll = COLLECT(exe, a.binaries, a.datas, name=NAME, upx=False)
