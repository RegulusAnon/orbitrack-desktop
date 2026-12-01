<div align="center">

# 🛰️ Orbitrack Desktop

**Application Windows open source et autonome de suivi de satellites en temps réel** — globe 3D et carte 2D, orbites, traces au sol, prédiction des passages et API REST locale, dans un seul `.exe`.

[![CI](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RegulusAnon/orbitrack-desktop)](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)
[![Licence : MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md) · **Français** · [Русский](README.ru.md)

![Orbitrack Desktop](docs/screenshot.png)

</div>

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Téléchargement et installation](#téléchargement-et-installation)
- [Utiliser l'application](#utiliser-lapplication)
- [Configuration](#configuration)
- [API REST locale](#api-rest-locale)
- [Générer le .exe](#générer-le-exe)
- [Exécuter depuis les sources](#exécuter-depuis-les-sources)
- [Architecture](#architecture)
- [Sources de données et précision](#sources-de-données-et-précision)
- [Dépannage](#dépannage)
- [Contribuer](#contribuer)
- [Licence et remerciements](#licence-et-remerciements)

## Fonctionnalités

- **Globe 3D / carte 2D interactifs** (CesiumJS dans Qt WebEngine) : vues 3D, 2D et Columbus, ombrage jour/nuit, fond de carte hors ligne.
- **Positions en temps réel** de milliers de satellites avec **SGP4/SDP4** (satellite.js dans un Web Worker ; python-sgp4 + Skyfield dans le moteur).
- Pour le satellite sélectionné : **orbite**, **trace au sol** passée/future, **empreinte de couverture**, ligne de visée vers vous, caméra de suivi.
- **Détails** : latitude, longitude, altitude, vitesse, éclairement/éclipse, période, apogée, périgée, inclinaison, excentricité, âge des éléments, opérateur, copie du TLE.
- **Votre position** (position de l'appareil, clic sur le globe ou coordonnées) : azimut, élévation, distance et **prochains passages** (lever, maximum, coucher, durée) ; cliquez sur un passage pour vous y rendre.
- **Voyage dans le temps** : mode direct, pause, avance et retour jusqu'à 1 h/s, frise chronologique, aller à n'importe quelle date.
- **Recherche et filtres** par nom, NORAD ID, désignation, groupe/catégorie et opérateur.
- **Mises à jour automatiques** depuis [CelesTrak](https://celestrak.org) (stations, plus brillants, GPS, Galileo, GLONASS, BeiDou, météo, science, radioamateur, Starlink… configurable), avec **cache local** : l'application fonctionne hors ligne.
- **Import** de fichiers TLE (2/3 lignes) et OMM JSON/CSV (*Fichier → Importer* ou onglet *Données*) et de n'importe quel groupe CelesTrak en un clic. NORAD ID à 6 chiffres pris en charge (OMM).
- **API REST locale** documentée avec Swagger tant que l'application est ouverte (`http://127.0.0.1:8765/docs`), plus un mode sans fenêtre `--server-only`.
- **Thème clair/sombre** et interface en **5 langues** (English, Português, Español, Français, Русский), synchronisés entre les menus natifs et le globe.
- **Catalogue de démonstration préchargé** (57 satellites) pour le tout premier lancement, même sans Internet.
- **Aucune dépendance à l'exécution** : Python, Qt et Chromium sont dans le paquet. Installateur, `.exe` portable unique ou ZIP.
- Chaque fenêtre affiche le pied de page **« Powered by Pantheon Team @ 2026 »**.

## Téléchargement et installation

Récupérez les derniers fichiers dans **[Releases](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)** :

| Fichier | Description |
| --- | --- |
| `Orbitrack-<version>-windows-x64-setup.exe` | **Installateur** (recommandé). Installation par utilisateur, sans droits administrateur ; raccourci dans le menu Démarrer ; désinstallateur. Assistant dans les 5 langues. |
| `Orbitrack-<version>-windows-x64-portable.exe` | **Fichier unique**, rien à installer. Le premier lancement prend quelques secondes de plus (il se décompresse dans un dossier temporaire). |
| `Orbitrack-<version>-windows-x64.zip` | Décompressez n'importe où (même sur une clé USB) et lancez `Orbitrack.exe`. |
| `SHA256SUMS.txt` | Sommes de contrôle des téléchargements. |

Prérequis : Windows 10 ou 11 64 bits, ~350 Mo d'espace disque, un GPU OpenGL/DirectX 11 (ou activez le rendu logiciel).

> Les binaires ne sont pas signés. SmartScreen peut afficher « Windows a protégé votre ordinateur » : cliquez sur **Informations complémentaires → Exécuter quand même**. Vous pouvez toujours [générer le .exe vous-même](#générer-le-exe).

Les données utilisateur (réglages, cache des satellites, journaux) sont stockées dans `%LOCALAPPDATA%\Orbitrack` et conservées à la désinstallation.

## Utiliser l'application

| Où | Ce que vous pouvez faire |
| --- | --- |
| Onglet **Satellites** | Rechercher par nom / NORAD ID / opérateur, activer des groupes, filtrer par opérateur, cliquer sur un satellite pour le sélectionner. |
| Onglet **Position** | Utiliser votre position, choisir sur le globe ou saisir des coordonnées. |
| Onglet **Données** | Importer un groupe CelesTrak (`oneweb`, `geo`, `iridium-NEXT`…), coller ou envoyer des TLE/OMM, actualiser ou supprimer des groupes. |
| Onglet **Réglages** | Langue, thème, noms, jour/nuit, affichage de l'orbite / trace au sol / empreinte. |
| Barre du haut | **En direct**, heure de la simulation (cliquez pour aller à une date), pause et accélération du temps (◀ = en arrière). |
| En bas | Horloge et frise de Cesium (faites glisser), vue initiale, 3D/2D/Columbus. |
| Panneau de détails | Données en direct, angles de visée, orbite, prochains passages, *Suivre*, *Copier le TLE*. |
| Menu **Fichier** | Importer un fichier TLE/OMM (`Ctrl+O`), ouvrir le dossier de données, quitter. |
| Menu **Affichage** | Thème (système/clair/sombre), langue, recharger, plein écran (`F11`), zoom. |
| Menu **Outils** | Actualiser les données maintenant (`Ctrl+R`), documentation de l'API locale, Réglages. |
| Menu **Aide** | Documentation, signaler un problème, À propos (`F1`). |

**Exemple – quand l'ISS passe-t-elle au-dessus de moi ?** Onglet *Position* → *Utiliser ma position* (ou saisissez `48.85`, `2.35`) → onglet *Satellites* → recherchez `ISS` → le panneau de détails liste les prochains passages ; cliquez sur l'un d'eux puis sur **10×**.

**Exemple – importer vos propres éléments :** *Fichier → Importer un fichier TLE / OMM…* et choisissez [`examples/sample-tle.txt`](examples/sample-tle.txt) : un groupe portant le nom du fichier apparaît dans l'onglet *Satellites*.

## Configuration

Les réglages se trouvent dans `%LOCALAPPDATA%\Orbitrack\config.toml` (créé avec des commentaires au premier lancement ; *Outils → Réglages* modifie les plus courants). Redémarrez après modification.

```toml
[app]
api_host = "127.0.0.1"      # "0.0.0.0" partage l'API sur votre réseau (définissez admin_token !)
api_port = 8765
theme = "system"            # system | light | dark
language = ""               # en | pt | es | fr | ru ("" = langue de Windows)
software_rendering = false  # true pour VM / bureau à distance / anciens GPU
check_updates_on_start = true

[server]
celestrak_groups = ["stations", "visual", "gps-ops", "galileo", "glo-ops", "beidou", "weather", "science", "amateur", "starlink"]
tle_refresh_hours = 12      # minimum 2 (politique d'utilisation de CelesTrak)
default_groups = ["stations", "visual"]
imagery_provider = "naturalearth"  # naturalearth (hors ligne) | osm | custom | ion
admin_token = ""
```

Les **variables d'environnement** ont priorité sur le fichier : `ORBITRACK_API_PORT`, `ORBITRACK_API_HOST`, `ORBITRACK_THEME`, `ORBITRACK_LANGUAGE`, `ORBITRACK_SOFTWARE_RENDERING`, `ORBITRACK_HOME` (dossier de données) et chaque clé de `[server]` en majuscules (`CELESTRAK_GROUPS=stations,gps-ops`, `TLE_REFRESH_HOURS=6`, …).

**Options de ligne de commande** (`Orbitrack.exe --help`) :

| Option | Effet |
| --- | --- |
| `--data-dir CHEMIN` | Utiliser un autre dossier de données (installation entièrement portable). |
| `--port N`, `--host H` | Adresse du serveur local. |
| `--software-rendering` | Rendu du globe par le processeur. |
| `--offline` | Ne pas contacter CelesTrak. |
| `--server-only` | Sans fenêtre : uniquement l'API REST (depuis une console). |
| `--self-test` | Vérifie le moteur, l'API et l'interface embarquée, écrit `self-test.json`, sort avec 0/1. |
| `--debug` | Journal détaillé. |

## API REST locale

Tant qu'Orbitrack est ouvert (ou avec `--server-only`), l'API est disponible sur `http://127.0.0.1:8765/api/v1`, documentation interactive sur `/docs`. C'est la même API que l'[édition web d'Orbitrack](https://github.com/RegulusAnon/orbitrack) : positions (une ou plusieurs), traces au sol, passages, éléments orbitaux, recherche, groupes, envois.

```bash
curl "http://127.0.0.1:8765/api/v1/satellites/25544/position?lat=48.85&lon=2.35"
curl "http://127.0.0.1:8765/api/v1/satellites/25544/passes?lat=45.50&lon=-73.57&days=3&min_elevation=20"
curl "http://127.0.0.1:8765/api/v1/positions?group=gps-ops"
curl -F group=mes-sats -F file=@examples/sample-tle.txt http://127.0.0.1:8765/api/v1/elements
```

Voir [`docs/API.md`](docs/API.md) et les clients dans [`examples/`](examples) (Python, Node.js, curl).

## Générer le .exe

Compilez sous Windows 10/11 x64 avec :

| Outil | Version | Rôle |
| --- | --- | --- |
| [Python](https://www.python.org/downloads/) | 3.11 – 3.13 (3.12 recommandé), cochez « Add to PATH » | application + PyInstaller |
| [Node.js](https://nodejs.org/) | 20 ou 22 LTS | compile l'interface web (CesiumJS) |
| [Git](https://git-scm.com/) | toute version | cloner |
| [Inno Setup 6](https://jrsoftware.org/isinfo.php) | facultatif | crée l'installateur |

**Une seule commande** (PowerShell, dans le dossier cloné) :

```powershell
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile
```

`build.ps1` crée `.venv`, installe `requirements-build.txt`, compile l'interface web, lance PyInstaller, crée l'installateur si Inno Setup est présent et exécute l'autotest. Résultats dans `release\` :

```
release\Orbitrack-1.0.0-windows-x64.zip            build en dossier, compressé
release\Orbitrack-1.0.0-windows-x64-setup.exe      installateur (Inno Setup)
release\Orbitrack-1.0.0-windows-x64-portable.exe   fichier unique (-OneFile)
dist\Orbitrack\Orbitrack.exe                       exécution directe
```

**Étape par étape** (ce que fait le script) :

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
cd web; npm ci; npm run build; cd ..          # -> web\dist
pyinstaller --noconfirm packaging\orbitrack.spec               # -> dist\Orbitrack\
$env:ORBITRACK_ONEFILE=1; pyinstaller --noconfirm packaging\orbitrack.spec   # -> dist\Orbitrack.exe
iscc /DAppVersion=1.0.0 packaging\installer.iss                # -> release\…-setup.exe
dist\Orbitrack\Orbitrack.exe --self-test --data-dir %TEMP%\ot  # code de sortie 0 = OK
```

Remarques : UPX est désactivé volontairement (il casse Qt WebEngine et provoque des faux positifs antivirus). Le spec retire les modules Qt inutilisés (Quick 3D, Charts, Multimedia…). Le même `packaging/build.py` produit des builds natifs sous Linux/macOS pour les tests.

**Les versions sont automatisées** : pousser un tag `vX.Y.Z` lance [`.github/workflows/release.yml`](.github/workflows/release.yml) sur un runner Windows, qui produit l'installateur, le `.exe` portable et le ZIP, les teste et les joint, avec les sommes de contrôle, à une release GitHub. Chaque push sur `main` produit aussi un ZIP en artefact de CI.

## Exécuter depuis les sources

```bash
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS : source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop                            # ou : pip install -e . && orbitrack
pytest                                                 # tests (QT_QPA_PLATFORM=offscreen en CI/sur serveur)
```

Pour travailler sur l'interface, lancez `python -m orbitrack_desktop --server-only` et `npm run dev` dans `web/` (Vite redirige `/api` vers le port 8000 par défaut : `VITE_API_PROXY=http://127.0.0.1:8765 npm run dev`).

## Architecture

```
┌──────────────────────────── Orbitrack.exe (un processus) ────────────────────────────┐
│ Fenêtre Qt (PySide6) : menus, dialogues (tous avec pied de page), thème/langue      │
│   └─ QWebEngineView ──HTTP──▶ serveur intégré 127.0.0.1:8765 (FastAPI + uvicorn)    │
│        UI React + CesiumJS        ├─ /            interface web (ressources locales) │
│        Web Worker : satellite.js  ├─ /api/v1      API REST (positions, passages…)    │
│                                   ├─ /api/v1/desktop  pont (thème, langue)            │
│                                   └─ orbitrack_core : cache SQLite, mise à jour      │
│                                      CelesTrak, SGP4/Skyfield, prédiction passages   │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

```
src/orbitrack_desktop/   shell Qt : app.py (CLI/démarrage), server.py, bridge.py, config.py, paths.py
  ui/                    window.py, dialogs.py, widgets.py (Footer), theme.py, i18n.py
src/orbitrack_core/      moteur partagé avec l'édition web : api, store, updater, orbit/, sources/
web/                     interface React + TypeScript + CesiumJS (src/components/Footer.tsx, src/lib/desktop.ts)
packaging/               orbitrack.spec (PyInstaller), build.py, installer.iss (Inno Setup), assets/
tests/                   pytest (moteur, shell bureau, dialogues)
examples/  docs/  scripts/
```

Plus de détails dans [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Sources de données et précision

- Éléments orbitaux de [CelesTrak](https://celestrak.org/NORAD/elements/) (données GP publiques), au format OMM JSON ; jamais retéléchargés avant 2 heures ([politique d'utilisation](https://celestrak.org/usage-policy.php)).
- SGP4 est précis à environ un kilomètre près de l'époque des éléments et se dégrade de quelques km par jour : idéal pour la visualisation et la planification d'observations, **pas** pour l'évitement de collisions.
- Le catalogue de démonstration est **synthétique** (orbites représentatives, positions non réelles), marqué « démo » et remplacé automatiquement par les données réelles.

## Dépannage

| Problème | Solution |
| --- | --- |
| Globe noir / « Vue 3D indisponible » | Acceptez de redémarrer avec le rendu logiciel, ou mettez `software_rendering = true` / lancez `Orbitrack.exe --software-rendering`. Fréquent sur VM et Bureau à distance. |
| Avertissement SmartScreen | *Informations complémentaires → Exécuter quand même* (build open source non signé), ou compilez-le vous-même. |
| L'antivirus signale le `.exe` portable | Faux positif connu pour les applications PyInstaller auto-extractibles ; utilisez l'installateur ou le ZIP et vérifiez le SHA-256. |
| Pas de données en direct, seulement « démo » | Vérifiez l'accès Internet/proxy à `celestrak.org` ; consultez `%LOCALAPPDATA%\Orbitrack\logs\orbitrack.log` ; *Outils → Actualiser les données maintenant*. |
| Position ou groupes enregistrés perdus | Ils sont liés au port du serveur ; gardez `api_port` fixe (un autre programme utilisait peut-être le 8765). |
| Repartir de zéro | Fermez l'application et supprimez `%LOCALAPPDATA%\Orbitrack`. |

## Contribuer

Les contributions sont bienvenues dans chacune des cinq langues : bugs, fonctionnalités, traductions, documentation. Lisez [CONTRIBUTING.md](CONTRIBUTING.md) et le [Code de conduite](CODE_OF_CONDUCT.md). Sécurité : [SECURITY.md](SECURITY.md).

## Licence et remerciements

[Licence MIT](LICENSE). Construit avec [PySide6/Qt](https://doc.qt.io/qtforpython/) (LGPLv3, liaison dynamique), [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js), [Skyfield](https://rhodesmill.org/skyfield/), [python-sgp4](https://github.com/brandon-rhodes/python-sgp4), [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/) (MIT), [PyInstaller](https://pyinstaller.org/) et [Inno Setup](https://jrsoftware.org/isinfo.php). Fond de carte : Natural Earth II (domaine public). Données orbitales : [CelesTrak](https://celestrak.org).

<div align="center"><sub>Powered by Pantheon Team @ 2026</sub></div>
