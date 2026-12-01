<div align="center">

# 🛰️ Orbitrack Desktop

**Aplicación para Windows de código abierto y autónoma que rastrea satélites en tiempo real** — globo 3D y mapa 2D, órbitas, trazas terrestres, predicción de pasos y API REST local, en un único `.exe`.

[![CI](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RegulusAnon/orbitrack-desktop)](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)
[![Licencia: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)

[English](README.md) · [Português](README.pt-BR.md) · **Español** · [Français](README.fr.md) · [Русский](README.ru.md)

![Orbitrack Desktop](docs/screenshot.png)

</div>

## Contenido

- [Funcionalidades](#funcionalidades)
- [Descarga e instalación](#descarga-e-instalación)
- [Uso de la aplicación](#uso-de-la-aplicación)
- [Configuración](#configuración)
- [API REST local](#api-rest-local)
- [Generar el .exe](#generar-el-exe)
- [Ejecutar desde el código fuente](#ejecutar-desde-el-código-fuente)
- [Arquitectura](#arquitectura)
- [Fuentes de datos y precisión](#fuentes-de-datos-y-precisión)
- [Solución de problemas](#solución-de-problemas)
- [Cómo contribuir](#cómo-contribuir)
- [Licencia y créditos](#licencia-y-créditos)

## Funcionalidades

- **Globo 3D / mapa 2D interactivo** (CesiumJS en Qt WebEngine): vistas 3D, 2D y Columbus, sombreado día/noche, mapa base sin conexión.
- **Posiciones en tiempo real** de miles de satélites con **SGP4/SDP4** (satellite.js en un Web Worker; python-sgp4 + Skyfield en el motor).
- Para el satélite seleccionado: **órbita**, **traza terrestre** pasada/futura, **huella de cobertura**, línea de visión hasta usted y cámara que lo sigue.
- **Detalles**: latitud, longitud, altitud, velocidad, iluminación/eclipse, período, apogeo, perigeo, inclinación, excentricidad, antigüedad de los elementos, operador, copia del TLE.
- **Su ubicación** (ubicación del dispositivo, clic en el globo o coordenadas): acimut, elevación, distancia y **próximos pasos** (salida, máximo, puesta, duración); haga clic en un paso para ir a él.
- **Viaje en el tiempo**: modo en vivo, pausa, avance y retroceso hasta 1 h/s, línea de tiempo desplazable, ir a cualquier fecha.
- **Búsqueda y filtros** por nombre, NORAD ID, designador, grupo/categoría y operador.
- **Actualización automática** desde [CelesTrak](https://celestrak.org) (estaciones, más brillantes, GPS, Galileo, GLONASS, BeiDou, meteorología, ciencia, radioaficionados, Starlink… configurable), con **caché local**: la aplicación funciona sin conexión.
- **Importación** de archivos TLE (2/3 líneas) y OMM JSON/CSV (*Archivo → Importar* o pestaña *Datos*) y de cualquier grupo de CelesTrak con un clic. Admite NORAD ID de 6 dígitos (OMM).
- **API REST local** con documentación Swagger mientras la aplicación está abierta (`http://127.0.0.1:8765/docs`), y modo sin ventana `--server-only`.
- **Tema claro/oscuro** e interfaz en **5 idiomas** (English, Português, Español, Français, Русский), sincronizados entre los menús nativos y el globo.
- **Catálogo de demostración precargado** (57 satélites) para el primer arranque, incluso sin Internet.
- **Sin dependencias en tiempo de ejecución**: Python, Qt y Chromium van dentro del paquete. Instalador, `.exe` portátil único o ZIP.
- Todas las ventanas muestran el pie **“Powered by Pantheon Team @ 2026”**.

## Descarga e instalación

Descargue los archivos más recientes en **[Releases](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)**:

| Archivo | Qué es |
| --- | --- |
| `Orbitrack-<versión>-windows-x64-setup.exe` | **Instalador** (recomendado). Instalación por usuario, sin permisos de administrador; acceso directo en el menú Inicio; desinstalador. Asistente en los 5 idiomas. |
| `Orbitrack-<versión>-windows-x64-portable.exe` | **Archivo único**, nada que instalar. El primer arranque tarda unos segundos más (se descomprime en una carpeta temporal). |
| `Orbitrack-<versión>-windows-x64.zip` | Descomprima en cualquier lugar (incluso un USB) y ejecute `Orbitrack.exe`. |
| `SHA256SUMS.txt` | Sumas de verificación de las descargas. |

Requisitos: Windows 10 u 11 de 64 bits, ~350 MB de disco, GPU con OpenGL/DirectX 11 (o active el renderizado por software).

> Los binarios no están firmados digitalmente. SmartScreen puede mostrar “Windows protegió su PC”: haga clic en **Más información → Ejecutar de todas formas**. Siempre puede [generar el .exe usted mismo](#generar-el-exe).

Los datos del usuario (configuración, caché de satélites, registros) se guardan en `%LOCALAPPDATA%\Orbitrack` y se conservan al desinstalar.

## Uso de la aplicación

| Dónde | Qué puede hacer |
| --- | --- |
| Pestaña **Satélites** | Buscar por nombre / NORAD ID / operador, activar y desactivar grupos, filtrar por operador, hacer clic en un satélite para seleccionarlo. |
| Pestaña **Ubicación** | Usar su ubicación, elegir en el globo o escribir coordenadas. |
| Pestaña **Datos** | Importar un grupo de CelesTrak (`oneweb`, `geo`, `iridium-NEXT`…), pegar o subir TLE/OMM, actualizar o eliminar grupos. |
| Pestaña **Ajustes** | Idioma, tema, nombres, día/noche, capas de órbita / traza terrestre / cobertura. |
| Barra superior | **En vivo**, hora de la simulación (clic para ir a una fecha), pausa y aceleración del tiempo (◀ = hacia atrás). |
| Parte inferior | Reloj y línea de tiempo de Cesium (arrastre para moverse), vista inicial, 3D/2D/Columbus. |
| Panel de detalles | Datos en vivo, ángulos de observación, órbita, próximos pasos, *Seguir*, *Copiar TLE*. |
| Menú **Archivo** | Importar archivo TLE/OMM (`Ctrl+O`), abrir la carpeta de datos, salir. |
| Menú **Ver** | Tema (sistema/claro/oscuro), idioma, recargar, pantalla completa (`F11`), zoom. |
| Menú **Herramientas** | Actualizar datos de satélites ahora (`Ctrl+R`), documentación de la API local, Configuración. |
| Menú **Ayuda** | Documentación, informar de un problema, Acerca de (`F1`). |

**Ejemplo – ¿cuándo pasa la ISS sobre mí?** Pestaña *Ubicación* → *Usar mi ubicación* (o escriba `40.42`, `-3.70`) → pestaña *Satélites* → busque `ISS` → el panel de detalles muestra los próximos pasos; haga clic en uno y luego en **10×**.

**Ejemplo – importar sus propios elementos:** *Archivo → Importar archivo TLE / OMM…* y elija [`examples/sample-tle.txt`](examples/sample-tle.txt): aparecerá un grupo con el nombre del archivo en la pestaña *Satélites*.

## Configuración

La configuración está en `%LOCALAPPDATA%\Orbitrack\config.toml` (se crea con comentarios en el primer arranque; *Herramientas → Configuración* edita las opciones habituales). Reinicie tras editar.

```toml
[app]
api_host = "127.0.0.1"      # "0.0.0.0" comparte la API en su red (¡defina admin_token!)
api_port = 8765
theme = "system"            # system | light | dark
language = ""               # en | pt | es | fr | ru ("" = idioma de Windows)
software_rendering = false  # true para VM / escritorio remoto / GPU antiguas
check_updates_on_start = true

[server]
celestrak_groups = ["stations", "visual", "gps-ops", "galileo", "glo-ops", "beidou", "weather", "science", "amateur", "starlink"]
tle_refresh_hours = 12      # mínimo 2 (política de uso de CelesTrak)
default_groups = ["stations", "visual"]
imagery_provider = "naturalearth"  # naturalearth (sin conexión) | osm | custom | ion
admin_token = ""
```

Las **variables de entorno** tienen prioridad sobre el archivo: `ORBITRACK_API_PORT`, `ORBITRACK_API_HOST`, `ORBITRACK_THEME`, `ORBITRACK_LANGUAGE`, `ORBITRACK_SOFTWARE_RENDERING`, `ORBITRACK_HOME` (carpeta de datos) y cada clave de `[server]` en mayúsculas (`CELESTRAK_GROUPS=stations,gps-ops`, `TLE_REFRESH_HOURS=6`, …).

**Opciones de línea de comandos** (`Orbitrack.exe --help`):

| Opción | Efecto |
| --- | --- |
| `--data-dir RUTA` | Usar otra carpeta de datos (instalación totalmente portátil). |
| `--port N`, `--host H` | Dirección del servidor local. |
| `--software-rendering` | Renderizar el globo en la CPU. |
| `--offline` | No contactar con CelesTrak. |
| `--server-only` | Sin ventana: solo la API REST (úselo desde una consola). |
| `--self-test` | Comprueba el motor, la API y la interfaz empaquetada, escribe `self-test.json`, sale con 0/1. |
| `--debug` | Registro detallado. |

## API REST local

Mientras Orbitrack está abierto (o con `--server-only`), la API está en `http://127.0.0.1:8765/api/v1`, con documentación interactiva en `/docs`. Es la misma API que la [edición web de Orbitrack](https://github.com/RegulusAnon/orbitrack): posiciones (una o varias), trazas terrestres, pasos, elementos orbitales, búsqueda, grupos, cargas.

```bash
curl "http://127.0.0.1:8765/api/v1/satellites/25544/position?lat=40.42&lon=-3.70"
curl "http://127.0.0.1:8765/api/v1/satellites/25544/passes?lat=19.43&lon=-99.13&days=3&min_elevation=20"
curl "http://127.0.0.1:8765/api/v1/positions?group=gps-ops"
curl -F group=mis-sats -F file=@examples/sample-tle.txt http://127.0.0.1:8765/api/v1/elements
```

Consulte [`docs/API.md`](docs/API.md) y los clientes en [`examples/`](examples) (Python, Node.js, curl).

## Generar el .exe

Compile en Windows 10/11 x64 con:

| Herramienta | Versión | Para qué |
| --- | --- | --- |
| [Python](https://www.python.org/downloads/) | 3.11 – 3.13 (se recomienda 3.12), marque “Add to PATH” | aplicación + PyInstaller |
| [Node.js](https://nodejs.org/) | 20 o 22 LTS | compila la interfaz web (CesiumJS) |
| [Git](https://git-scm.com/) | cualquiera | clonar |
| [Inno Setup 6](https://jrsoftware.org/isinfo.php) | opcional | crea el instalador |

**Un solo comando** (PowerShell, en la carpeta clonada):

```powershell
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile
```

`build.ps1` crea `.venv`, instala `requirements-build.txt`, compila la interfaz web, ejecuta PyInstaller, crea el instalador si Inno Setup está instalado y ejecuta la autoprueba. Resultados en `release\`:

```
release\Orbitrack-1.0.0-windows-x64.zip            compilación en carpeta, comprimida
release\Orbitrack-1.0.0-windows-x64-setup.exe      instalador (Inno Setup)
release\Orbitrack-1.0.0-windows-x64-portable.exe   archivo único (-OneFile)
dist\Orbitrack\Orbitrack.exe                       ejecución directa
```

**Paso a paso** (lo que hace el script):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
cd web; npm ci; npm run build; cd ..          # -> web\dist
pyinstaller --noconfirm packaging\orbitrack.spec               # -> dist\Orbitrack\
$env:ORBITRACK_ONEFILE=1; pyinstaller --noconfirm packaging\orbitrack.spec   # -> dist\Orbitrack.exe
iscc /DAppVersion=1.0.0 packaging\installer.iss                # -> release\…-setup.exe
dist\Orbitrack\Orbitrack.exe --self-test --data-dir %TEMP%\ot  # código de salida 0 = OK
```

Notas: UPX está desactivado a propósito (rompe Qt WebEngine y provoca falsos positivos de antivirus). El spec elimina módulos Qt no usados (Quick 3D, Charts, Multimedia…). El mismo `packaging/build.py` genera compilaciones nativas en Linux/macOS para pruebas.

**Las versiones se publican automáticamente**: al subir una etiqueta `vX.Y.Z` se ejecuta [`.github/workflows/release.yml`](.github/workflows/release.yml) en un runner de Windows, que genera el instalador, el `.exe` portátil y el ZIP, los prueba y los adjunta, con sumas de verificación, a una versión de GitHub. Cada push a `main` también genera un ZIP como artefacto de CI.

## Ejecutar desde el código fuente

```bash
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop                            # o: pip install -e . && orbitrack
pytest                                                 # pruebas (QT_QPA_PLATFORM=offscreen en CI/servidores)
```

Para trabajar en la interfaz, ejecute `python -m orbitrack_desktop --server-only` y `npm run dev` en `web/` (Vite redirige `/api` al puerto 8000 por defecto: `VITE_API_PROXY=http://127.0.0.1:8765 npm run dev`).

## Arquitectura

```
┌──────────────────────────── Orbitrack.exe (un proceso) ──────────────────────────────┐
│ Ventana Qt (PySide6): menús, diálogos (todos con pie), tema/idioma                  │
│   └─ QWebEngineView ──HTTP──▶ servidor integrado 127.0.0.1:8765 (FastAPI + uvicorn) │
│        UI React + CesiumJS        ├─ /            interfaz web (recursos offline)    │
│        Web Worker: satellite.js   ├─ /api/v1      API REST (posiciones, pasos…)      │
│                                   ├─ /api/v1/desktop  puente (tema, idioma)           │
│                                   └─ orbitrack_core: caché SQLite, actualizador      │
│                                      CelesTrak, SGP4/Skyfield, predicción de pasos   │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

```
src/orbitrack_desktop/   shell Qt: app.py (CLI/arranque), server.py, bridge.py, config.py, paths.py
  ui/                    window.py, dialogs.py, widgets.py (Footer), theme.py, i18n.py
src/orbitrack_core/      motor compartido con la edición web: api, store, updater, orbit/, sources/
web/                     interfaz React + TypeScript + CesiumJS (src/components/Footer.tsx, src/lib/desktop.ts)
packaging/               orbitrack.spec (PyInstaller), build.py, installer.iss (Inno Setup), assets/
tests/                   pytest (motor, shell de escritorio, diálogos)
examples/  docs/  scripts/
```

Más en [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Fuentes de datos y precisión

- Elementos orbitales de [CelesTrak](https://celestrak.org/NORAD/elements/) (datos GP públicos), en OMM JSON; nunca se vuelven a descargar antes de 2 horas ([política de uso](https://celestrak.org/usage-policy.php)).
- SGP4 tiene una precisión del orden de un kilómetro cerca de la época de los elementos y empeora unos km por día: ideal para visualización y planificación de observaciones, **no** para evitar colisiones.
- El catálogo de demostración es **sintético** (órbitas representativas, no posiciones reales), marcado como “demo” y reemplazado automáticamente por datos reales.

## Solución de problemas

| Problema | Solución |
| --- | --- |
| Globo negro / “Vista 3D no disponible” | Acepte reiniciar con renderizado por software, o defina `software_rendering = true` / ejecute `Orbitrack.exe --software-rendering`. Habitual en VM y Escritorio remoto. |
| Aviso de SmartScreen | *Más información → Ejecutar de todas formas* (compilación de código abierto sin firma), o compílelo usted. |
| El antivirus marca el `.exe` portátil | Falso positivo conocido en aplicaciones PyInstaller autoextraíbles; use el instalador o el ZIP y verifique el SHA-256. |
| Sin datos en vivo, solo “demo” | Compruebe el acceso a Internet/proxy a `celestrak.org`; vea `%LOCALAPPDATA%\Orbitrack\logs\orbitrack.log`; *Herramientas → Actualizar datos de satélites ahora*. |
| Se perdió la ubicación o los grupos guardados | Se guardan por puerto del servidor; mantenga `api_port` fijo (otro programa puede estar usando el 8765). |
| Empezar de cero | Cierre la aplicación y borre `%LOCALAPPDATA%\Orbitrack`. |

## Cómo contribuir

Las contribuciones son bienvenidas en cualquiera de los cinco idiomas: errores, funcionalidades, traducciones, documentación. Lea [CONTRIBUTING.md](CONTRIBUTING.md) y el [Código de Conducta](CODE_OF_CONDUCT.md). Seguridad: [SECURITY.md](SECURITY.md).

## Licencia y créditos

[Licencia MIT](LICENSE). Hecho con [PySide6/Qt](https://doc.qt.io/qtforpython/) (LGPLv3, enlazado dinámicamente), [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js), [Skyfield](https://rhodesmill.org/skyfield/), [python-sgp4](https://github.com/brandon-rhodes/python-sgp4), [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/) (MIT), [PyInstaller](https://pyinstaller.org/) e [Inno Setup](https://jrsoftware.org/isinfo.php). Mapa base: Natural Earth II (dominio público). Datos orbitales: [CelesTrak](https://celestrak.org).

<div align="center"><sub>Powered by Pantheon Team @ 2026</sub></div>
