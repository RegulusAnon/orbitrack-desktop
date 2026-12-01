<div align="center">

# 🛰️ Orbitrack Desktop

**Открытое автономное приложение для Windows, отслеживающее спутники в реальном времени** — 3D-глобус и 2D-карта, орбиты, наземные трассы, прогноз пролётов и локальный REST API в одном `.exe`.

[![CI](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RegulusAnon/orbitrack-desktop)](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)
[![Лицензия: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md) · [Français](README.fr.md) · **Русский**

![Orbitrack Desktop](docs/screenshot.png)

</div>

## Содержание

- [Возможности](#возможности)
- [Загрузка и установка](#загрузка-и-установка)
- [Работа с приложением](#работа-с-приложением)
- [Настройка](#настройка)
- [Локальный REST API](#локальный-rest-api)
- [Сборка .exe](#сборка-exe)
- [Запуск из исходного кода](#запуск-из-исходного-кода)
- [Архитектура](#архитектура)
- [Источники данных и точность](#источники-данных-и-точность)
- [Решение проблем](#решение-проблем)
- [Участие в проекте](#участие-в-проекте)
- [Лицензия и благодарности](#лицензия-и-благодарности)

## Возможности

- **Интерактивный 3D-глобус / 2D-карта** (CesiumJS в Qt WebEngine): виды 3D, 2D и Columbus, освещение день/ночь, подложка без сети.
- **Положение тысяч спутников в реальном времени** по **SGP4/SDP4** (satellite.js в Web Worker; python-sgp4 + Skyfield в движке).
- Для выбранного спутника: **орбита**, прошлая и будущая **наземная трасса**, **зона видимости**, линия визирования до вас, камера слежения.
- **Сведения**: широта, долгота, высота, скорость, освещённость/тень, период, апогей, перигей, наклонение, эксцентриситет, возраст элементов, оператор, копирование TLE.
- **Ваше местоположение** (геолокация, щелчок по глобусу или координаты): азимут, угол места, дальность и **ближайшие пролёты** (восход, максимум, заход, длительность); щёлкните по пролёту, чтобы перейти к нему.
- **Путешествие во времени**: реальное время, пауза, перемотка вперёд и назад до 1 ч/с, шкала времени, переход к любой дате.
- **Поиск и фильтры** по названию, NORAD ID, обозначению, группе/категории и оператору.
- **Автоматическое обновление** с [CelesTrak](https://celestrak.org) (станции, самые яркие, GPS, Galileo, ГЛОНАСС, BeiDou, метеоспутники, научные, радиолюбительские, Starlink… настраивается) с **локальным кэшем** — приложение работает без сети.
- **Импорт** файлов TLE (2/3 строки), OMM JSON/CSV (*Файл → Импорт* или вкладка *Данные*) и любой группы CelesTrak в один щелчок. Поддерживаются шестизначные NORAD ID (OMM).
- **Локальный REST API** с документацией Swagger, пока приложение открыто (`http://127.0.0.1:8765/docs`), и режим без окна `--server-only`.
- **Светлая/тёмная тема** и интерфейс на **5 языках** (English, Português, Español, Français, Русский), синхронизированные между меню и глобусом.
- **Предзагруженный демонстрационный каталог** (57 спутников) для первого запуска даже без Интернета.
- **Никаких внешних зависимостей**: Python, Qt и Chromium уже внутри пакета. Установщик, переносимый `.exe` или ZIP.
- В каждом окне есть нижняя строка **«Powered by Pantheon Team @ 2026»**.

## Загрузка и установка

Скачайте последние файлы на странице **[Releases](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)**:

| Файл | Что это |
| --- | --- |
| `Orbitrack-<версия>-windows-x64-setup.exe` | **Установщик** (рекомендуется). Установка для текущего пользователя без прав администратора; ярлык в меню «Пуск»; деинсталлятор. Мастер на 5 языках. |
| `Orbitrack-<версия>-windows-x64-portable.exe` | **Один файл**, ничего устанавливать не нужно. Первый запуск на несколько секунд дольше (распаковка во временную папку). |
| `Orbitrack-<версия>-windows-x64.zip` | Распакуйте куда угодно (даже на флешку) и запустите `Orbitrack.exe`. |
| `SHA256SUMS.txt` | Контрольные суммы загрузок. |

Требования: Windows 10 или 11 (64 бит), ~350 МБ на диске, видеокарта с OpenGL/DirectX 11 (или включите программную отрисовку).

> Файлы не подписаны цифровой подписью. SmartScreen может показать «Система Windows защитила ваш компьютер»: нажмите **Подробнее → Выполнить в любом случае**. Вы всегда можете [собрать .exe самостоятельно](#сборка-exe).

Данные пользователя (настройки, кэш спутников, журналы) хранятся в `%LOCALAPPDATA%\Orbitrack` и сохраняются при удалении программы.

## Работа с приложением

| Где | Что можно сделать |
| --- | --- |
| Вкладка **Спутники** | Поиск по названию / NORAD ID / оператору, включение групп, фильтр по оператору, выбор спутника щелчком. |
| Вкладка **Место** | Определить местоположение, выбрать на глобусе или ввести координаты. |
| Вкладка **Данные** | Импорт группы CelesTrak (`oneweb`, `geo`, `iridium-NEXT`…), вставка или загрузка TLE/OMM, обновление и удаление групп. |
| Вкладка **Настройки** | Язык, тема, названия, день/ночь, отображение орбиты / трассы / зоны видимости. |
| Верхняя панель | **Сейчас**, время моделирования (щёлкните, чтобы выбрать дату), пауза и ускорение времени (◀ = назад). |
| Внизу | Часы и шкала времени Cesium (перетаскивайте), начальный вид, 3D/2D/Columbus. |
| Панель сведений | Текущие данные, углы наблюдения, орбита, ближайшие пролёты, *Следить*, *Копировать TLE*. |
| Меню **Файл** | Импорт файла TLE/OMM (`Ctrl+O`), открыть папку данных, выход. |
| Меню **Вид** | Тема (системная/светлая/тёмная), язык, перезагрузка, полный экран (`F11`), масштаб. |
| Меню **Сервис** | Обновить данные спутников сейчас (`Ctrl+R`), документация локального API, Настройки. |
| Меню **Справка** | Документация, сообщить о проблеме, О программе (`F1`). |

**Пример — когда МКС пролетит надо мной?** Вкладка *Место* → *Определить автоматически* (или введите `55.75`, `37.62`) → вкладка *Спутники* → найдите `ISS` → в панели сведений перечислены ближайшие пролёты; щёлкните по одному и включите **10×**.

**Пример — импорт собственных элементов:** *Файл → Импорт файла TLE / OMM…* и выберите [`examples/sample-tle.txt`](examples/sample-tle.txt) — на вкладке *Спутники* появится группа с именем файла.

## Настройка

Настройки хранятся в `%LOCALAPPDATA%\Orbitrack\config.toml` (создаётся с комментариями при первом запуске; основные параметры меняются через *Сервис → Настройки*). После изменения перезапустите приложение.

```toml
[app]
api_host = "127.0.0.1"      # "0.0.0.0" открывает API в вашей сети (задайте admin_token!)
api_port = 8765
theme = "system"            # system | light | dark
language = ""               # en | pt | es | fr | ru ("" = язык Windows)
software_rendering = false  # true для ВМ / удалённого рабочего стола / старых видеокарт
check_updates_on_start = true

[server]
celestrak_groups = ["stations", "visual", "gps-ops", "galileo", "glo-ops", "beidou", "weather", "science", "amateur", "starlink"]
tle_refresh_hours = 12      # минимум 2 (правила использования CelesTrak)
default_groups = ["stations", "visual"]
imagery_provider = "naturalearth"  # naturalearth (без сети) | osm | custom | ion
admin_token = ""
```

**Переменные окружения** имеют приоритет над файлом: `ORBITRACK_API_PORT`, `ORBITRACK_API_HOST`, `ORBITRACK_THEME`, `ORBITRACK_LANGUAGE`, `ORBITRACK_SOFTWARE_RENDERING`, `ORBITRACK_HOME` (папка данных) и любой ключ `[server]` заглавными буквами (`CELESTRAK_GROUPS=stations,glo-ops`, `TLE_REFRESH_HOURS=6`, …).

**Параметры командной строки** (`Orbitrack.exe --help`):

| Параметр | Действие |
| --- | --- |
| `--data-dir ПУТЬ` | Другая папка данных (полностью переносимая установка). |
| `--port N`, `--host H` | Адрес локального сервера. |
| `--software-rendering` | Отрисовка глобуса на процессоре. |
| `--offline` | Не обращаться к CelesTrak. |
| `--server-only` | Без окна: только REST API (запускайте из консоли). |
| `--self-test` | Проверка движка, API и встроенного интерфейса, запись `self-test.json`, код выхода 0/1. |
| `--debug` | Подробный журнал. |

## Локальный REST API

Пока Orbitrack открыт (или с `--server-only`), API доступен по адресу `http://127.0.0.1:8765/api/v1`, интерактивная документация — `/docs`. Это тот же API, что и в [веб-версии Orbitrack](https://github.com/RegulusAnon/orbitrack): положения (одного или многих спутников), наземные трассы, пролёты, орбитальные элементы, поиск, группы, загрузка.

```bash
curl "http://127.0.0.1:8765/api/v1/satellites/25544/position?lat=55.75&lon=37.62"
curl "http://127.0.0.1:8765/api/v1/satellites/25544/passes?lat=55.03&lon=82.92&days=3&min_elevation=20"
curl "http://127.0.0.1:8765/api/v1/positions?group=glo-ops"
curl -F group=my-sats -F file=@examples/sample-tle.txt http://127.0.0.1:8765/api/v1/elements
```

См. [`docs/API.md`](docs/API.md) и клиенты в [`examples/`](examples) (Python, Node.js, curl).

## Сборка .exe

Собирайте в Windows 10/11 x64. Понадобятся:

| Инструмент | Версия | Назначение |
| --- | --- | --- |
| [Python](https://www.python.org/downloads/) | 3.11 – 3.13 (рекомендуется 3.12), отметьте «Add to PATH» | приложение + PyInstaller |
| [Node.js](https://nodejs.org/) | 20 или 22 LTS | сборка веб-интерфейса (CesiumJS) |
| [Git](https://git-scm.com/) | любая | клонирование |
| [Inno Setup 6](https://jrsoftware.org/isinfo.php) | необязательно | создание установщика |

**Одна команда** (PowerShell, в папке репозитория):

```powershell
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile
```

`build.ps1` создаёт `.venv`, устанавливает `requirements-build.txt`, собирает веб-интерфейс, запускает PyInstaller, создаёт установщик (если установлен Inno Setup) и выполняет самопроверку. Результаты в `release\`:

```
release\Orbitrack-1.0.0-windows-x64.zip            сборка-папка в архиве
release\Orbitrack-1.0.0-windows-x64-setup.exe      установщик (Inno Setup)
release\Orbitrack-1.0.0-windows-x64-portable.exe   один файл (-OneFile)
dist\Orbitrack\Orbitrack.exe                       запуск напрямую
```

**Пошагово** (что делает скрипт):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
cd web; npm ci; npm run build; cd ..          # -> web\dist
pyinstaller --noconfirm packaging\orbitrack.spec               # -> dist\Orbitrack\
$env:ORBITRACK_ONEFILE=1; pyinstaller --noconfirm packaging\orbitrack.spec   # -> dist\Orbitrack.exe
iscc /DAppVersion=1.0.0 packaging\installer.iss                # -> release\…-setup.exe
dist\Orbitrack\Orbitrack.exe --self-test --data-dir %TEMP%\ot  # код выхода 0 = OK
```

Примечания: UPX намеренно отключён (он ломает Qt WebEngine и вызывает ложные срабатывания антивирусов). Spec-файл исключает неиспользуемые модули Qt (Quick 3D, Charts, Multimedia…). Тот же `packaging/build.py` создаёт нативные сборки в Linux/macOS для тестирования.

**Релизы автоматизированы**: при отправке тега `vX.Y.Z` запускается [`.github/workflows/release.yml`](.github/workflows/release.yml) на Windows-раннере — он собирает установщик, переносимый `.exe` и ZIP, проверяет их и прикрепляет вместе с контрольными суммами к релизу GitHub. Каждый push в `main` также создаёт ZIP-артефакт в CI.

## Запуск из исходного кода

```bash
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop                            # или: pip install -e . && orbitrack
pytest                                                 # тесты (QT_QPA_PLATFORM=offscreen в CI/на серверах)
```

Для работы над интерфейсом запустите `python -m orbitrack_desktop --server-only` и `npm run dev` в `web/` (Vite по умолчанию проксирует `/api` на порт 8000: `VITE_API_PROXY=http://127.0.0.1:8765 npm run dev`).

## Архитектура

```
┌──────────────────────────── Orbitrack.exe (один процесс) ────────────────────────────┐
│ Окно Qt (PySide6): меню, диалоги (все с нижней строкой), тема/язык                  │
│   └─ QWebEngineView ──HTTP──▶ встроенный сервер 127.0.0.1:8765 (FastAPI + uvicorn)  │
│        React UI + CesiumJS        ├─ /            веб-интерфейс (локальные ресурсы)  │
│        Web Worker: satellite.js   ├─ /api/v1      REST API (положения, пролёты…)     │
│                                   ├─ /api/v1/desktop  мост (тема, язык)               │
│                                   └─ orbitrack_core: кэш SQLite, обновление          │
│                                      CelesTrak, SGP4/Skyfield, прогноз пролётов      │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

```
src/orbitrack_desktop/   оболочка Qt: app.py (CLI/запуск), server.py, bridge.py, config.py, paths.py
  ui/                    window.py, dialogs.py, widgets.py (Footer), theme.py, i18n.py
src/orbitrack_core/      движок, общий с веб-версией: api, store, updater, orbit/, sources/
web/                     интерфейс React + TypeScript + CesiumJS (src/components/Footer.tsx, src/lib/desktop.ts)
packaging/               orbitrack.spec (PyInstaller), build.py, installer.iss (Inno Setup), assets/
tests/                   pytest (движок, оболочка, диалоги)
examples/  docs/  scripts/
```

Подробнее — в [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Источники данных и точность

- Орбитальные элементы — [CelesTrak](https://celestrak.org/NORAD/elements/) (открытые данные GP) в формате OMM JSON; повторная загрузка не чаще раза в 2 часа ([правила использования](https://celestrak.org/usage-policy.php)).
- Точность SGP4 — порядка километра вблизи эпохи элементов, ухудшается на несколько километров в сутки: отлично для визуализации и планирования наблюдений, но **не** для предотвращения столкновений.
- Демонстрационный каталог **синтетический** (типичные орбиты, а не реальные положения), помечен «демо» и автоматически заменяется реальными данными.

## Решение проблем

| Проблема | Решение |
| --- | --- |
| Чёрный глобус / «3D-вид недоступен» | Согласитесь на перезапуск с программной отрисовкой или задайте `software_rendering = true` / запустите `Orbitrack.exe --software-rendering`. Типично для ВМ и удалённого рабочего стола. |
| Предупреждение SmartScreen | *Подробнее → Выполнить в любом случае* (неподписанная открытая сборка) или соберите сами. |
| Антивирус ругается на переносимый `.exe` | Известное ложное срабатывание на самораспаковывающиеся приложения PyInstaller; используйте установщик или ZIP и проверьте SHA-256. |
| Нет актуальных данных, только «демо» | Проверьте доступ к `celestrak.org` (Интернет/прокси); см. `%LOCALAPPDATA%\Orbitrack\logs\orbitrack.log`; *Сервис → Обновить данные спутников сейчас*. |
| Пропали сохранённые место или группы | Они привязаны к порту сервера; не меняйте `api_port` (порт 8765 мог быть занят другой программой). |
| Начать с нуля | Закройте приложение и удалите `%LOCALAPPDATA%\Orbitrack`. |

## Участие в проекте

Мы рады вкладу на любом из пяти языков — ошибки, функции, переводы, документация. Прочитайте [CONTRIBUTING.md](CONTRIBUTING.md) и [Кодекс поведения](CODE_OF_CONDUCT.md). Безопасность: [SECURITY.md](SECURITY.md).

## Лицензия и благодарности

[Лицензия MIT](LICENSE). Используются [PySide6/Qt](https://doc.qt.io/qtforpython/) (LGPLv3, динамическая компоновка), [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js), [Skyfield](https://rhodesmill.org/skyfield/), [python-sgp4](https://github.com/brandon-rhodes/python-sgp4), [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/) (MIT), [PyInstaller](https://pyinstaller.org/) и [Inno Setup](https://jrsoftware.org/isinfo.php). Подложка: Natural Earth II (общественное достояние). Орбитальные данные: [CelesTrak](https://celestrak.org).

<div align="center"><sub>Powered by Pantheon Team @ 2026</sub></div>
