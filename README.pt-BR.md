<div align="center">

# 🛰️ Orbitrack Desktop

**Aplicativo Windows open-source e autocontido que rastreia satélites em tempo real** — globo 3D e mapa 2D, órbitas, ground track, previsão de passagens e API REST local, em um único `.exe`.

[![CI](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml/badge.svg)](https://github.com/RegulusAnon/orbitrack-desktop/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/RegulusAnon/orbitrack-desktop)](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)
[![Licença: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)

[English](README.md) · **Português** · [Español](README.es.md) · [Français](README.fr.md) · [Русский](README.ru.md)

![Orbitrack Desktop](docs/screenshot.png)

</div>

## Sumário

- [Funcionalidades](#funcionalidades)
- [Download e instalação](#download-e-instalação)
- [Usando o aplicativo](#usando-o-aplicativo)
- [Configuração](#configuração)
- [API REST local](#api-rest-local)
- [Gerando o .exe](#gerando-o-exe)
- [Executando a partir do código-fonte](#executando-a-partir-do-código-fonte)
- [Arquitetura](#arquitetura)
- [Fontes de dados e precisão](#fontes-de-dados-e-precisão)
- [Solução de problemas](#solução-de-problemas)
- [Como contribuir](#como-contribuir)
- [Licença e créditos](#licença-e-créditos)

## Funcionalidades

- **Globo 3D / mapa 2D interativo** (CesiumJS no Qt WebEngine): vistas 3D, 2D e Columbus, sombreamento dia/noite, mapa base offline.
- **Posições em tempo real** de milhares de satélites com **SGP4/SDP4** (satellite.js em um Web Worker; python-sgp4 + Skyfield no motor).
- Para o satélite selecionado: **órbita**, **ground track** passado/futuro, **área de cobertura**, linha de visada até você e câmera que o segue.
- **Detalhes**: latitude, longitude, altitude, velocidade, iluminação/eclipse, período, apogeu, perigeu, inclinação, excentricidade, idade dos elementos, operador, cópia do TLE.
- **Sua localização** (localização do dispositivo, clique no globo ou coordenadas): azimute, elevação, distância e **próximas passagens** (nascer, máximo, ocaso, duração) — clique em uma passagem para ir até ela.
- **Viagem no tempo**: modo ao vivo, pausa, avanço e retrocesso até 1 h/s, linha do tempo arrastável, ir para qualquer data.
- **Busca e filtros** por nome, NORAD ID, designador, grupo/categoria e operador.
- **Atualização automática** a partir do [CelesTrak](https://celestrak.org) (estações, mais brilhantes, GPS, Galileo, GLONASS, BeiDou, meteorologia, ciência, radioamador, Starlink… configurável), com **cache local** — o app funciona offline.
- **Importação** de arquivos TLE (2/3 linhas) e OMM JSON/CSV (*Arquivo → Importar* ou aba *Dados*) e de qualquer grupo do CelesTrak com um clique. NORAD IDs de 6 dígitos suportados (OMM).
- **API REST local** com documentação Swagger enquanto o app está aberto (`http://127.0.0.1:8765/docs`), além do modo sem janela `--server-only`.
- **Tema claro/escuro** e interface em **5 idiomas** (English, Português, Español, Français, Русский), sincronizados entre os menus nativos e o globo.
- **Catálogo de demonstração pré-carregado** (57 satélites) para a primeira execução, mesmo sem Internet.
- **Sem dependências em tempo de execução**: Python, Qt e Chromium vão dentro do pacote. Instalador, `.exe` portátil único ou ZIP.
- Toda janela exibe o rodapé **“Powered by Pantheon Team @ 2026”**.

## Download e instalação

Baixe os arquivos mais recentes em **[Releases](https://github.com/RegulusAnon/orbitrack-desktop/releases/latest)**:

| Arquivo | O que é |
| --- | --- |
| `Orbitrack-<versão>-windows-x64-setup.exe` | **Instalador** (recomendado). Instalação por usuário, sem precisar de administrador; atalho no menu Iniciar; desinstalador. Assistente nos 5 idiomas. |
| `Orbitrack-<versão>-windows-x64-portable.exe` | **Arquivo único**, nada a instalar. A primeira abertura demora alguns segundos a mais (ele se descompacta numa pasta temporária). |
| `Orbitrack-<versão>-windows-x64.zip` | Descompacte em qualquer lugar (até num pendrive) e execute `Orbitrack.exe`. |
| `SHA256SUMS.txt` | Somas de verificação dos downloads. |

Requisitos: Windows 10 ou 11 de 64 bits, ~350 MB de disco, GPU com OpenGL/DirectX 11 (ou ative a renderização por software).

> Os binários não são assinados digitalmente. O SmartScreen pode mostrar “O Windows protegeu o computador”: clique em **Mais informações → Executar assim mesmo**. Você sempre pode [gerar o .exe por conta própria](#gerando-o-exe).

Os dados do usuário (configurações, cache de satélites, logs) ficam em `%LOCALAPPDATA%\Orbitrack` e são mantidos ao desinstalar.

## Usando o aplicativo

| Onde | O que fazer |
| --- | --- |
| Aba **Satélites** | Buscar por nome / NORAD ID / operador, ligar e desligar grupos, filtrar por operador, clicar num satélite para selecioná-lo. |
| Aba **Local** | Usar sua localização, escolher no globo ou digitar coordenadas. |
| Aba **Dados** | Importar um grupo do CelesTrak (`oneweb`, `geo`, `iridium-NEXT`…), colar ou enviar TLE/OMM, atualizar ou excluir grupos. |
| Aba **Ajustes** | Idioma, tema, nomes, dia/noite, sobreposições de órbita / ground track / cobertura. |
| Barra superior | **Ao vivo**, horário da simulação (clique para ir a uma data), pausa e aceleração do tempo (◀ = para trás). |
| Parte inferior | Relógio e linha do tempo do Cesium (arraste para navegar), vista inicial, 3D/2D/Columbus. |
| Painel de detalhes | Dados ao vivo, ângulos de visada, órbita, próximas passagens, *Seguir*, *Copiar TLE*. |
| Menu **Arquivo** | Importar arquivo TLE/OMM (`Ctrl+O`), abrir a pasta de dados, sair. |
| Menu **Exibir** | Tema (sistema/claro/escuro), idioma, recarregar, tela cheia (`F11`), zoom. |
| Menu **Ferramentas** | Atualizar dados dos satélites agora (`Ctrl+R`), documentação da API local, Configurações. |
| Menu **Ajuda** | Documentação, relatar um problema, Sobre (`F1`). |

**Exemplo – quando a ISS passa sobre mim?** Aba *Local* → *Usar minha localização* (ou digite `-23.55`, `-46.63`) → aba *Satélites* → busque `ISS` → o painel de detalhes lista as próximas passagens; clique numa e depois em **10×**.

**Exemplo – importar seus próprios elementos:** *Arquivo → Importar arquivo TLE / OMM…* e escolha [`examples/sample-tle.txt`](examples/sample-tle.txt) — um grupo com o nome do arquivo aparece na aba *Satélites*.

## Configuração

As configurações ficam em `%LOCALAPPDATA%\Orbitrack\config.toml` (criado com comentários na primeira execução; *Ferramentas → Configurações* edita as mais comuns). Reinicie após editar.

```toml
[app]
api_host = "127.0.0.1"      # "0.0.0.0" compartilha a API na sua rede (defina admin_token!)
api_port = 8765
theme = "system"            # system | light | dark
language = ""               # en | pt | es | fr | ru ("" = idioma do Windows)
software_rendering = false  # true para VMs / área de trabalho remota / GPUs antigas
check_updates_on_start = true

[server]
celestrak_groups = ["stations", "visual", "gps-ops", "galileo", "glo-ops", "beidou", "weather", "science", "amateur", "starlink"]
tle_refresh_hours = 12      # mínimo 2 (política de uso do CelesTrak)
default_groups = ["stations", "visual"]
imagery_provider = "naturalearth"  # naturalearth (offline) | osm | custom | ion
admin_token = ""
```

**Variáveis de ambiente** sobrescrevem o arquivo: `ORBITRACK_API_PORT`, `ORBITRACK_API_HOST`, `ORBITRACK_THEME`, `ORBITRACK_LANGUAGE`, `ORBITRACK_SOFTWARE_RENDERING`, `ORBITRACK_HOME` (pasta de dados) e cada chave de `[server]` em maiúsculas (`CELESTRAK_GROUPS=stations,gps-ops`, `TLE_REFRESH_HOURS=6`, …).

**Opções de linha de comando** (`Orbitrack.exe --help`):

| Opção | Efeito |
| --- | --- |
| `--data-dir CAMINHO` | Usar outra pasta de dados (instalação totalmente portátil). |
| `--port N`, `--host H` | Endereço do servidor local. |
| `--software-rendering` | Renderizar o globo na CPU. |
| `--offline` | Não contatar o CelesTrak. |
| `--server-only` | Sem janela: executa só a API REST (use num console). |
| `--self-test` | Verifica motor, API e interface empacotada, grava `self-test.json`, sai com 0/1. |
| `--debug` | Log detalhado. |

## API REST local

Enquanto o Orbitrack está aberto (ou com `--server-only`), a API fica em `http://127.0.0.1:8765/api/v1` — documentação interativa em `/docs`. É a mesma API da [edição web do Orbitrack](https://github.com/RegulusAnon/orbitrack): posições (uma ou várias), ground tracks, passagens, elementos orbitais, busca, grupos, uploads.

```bash
curl "http://127.0.0.1:8765/api/v1/satellites/25544/position?lat=-23.55&lon=-46.63"
curl "http://127.0.0.1:8765/api/v1/satellites/25544/passes?lat=-22.91&lon=-43.17&days=3&min_elevation=20"
curl "http://127.0.0.1:8765/api/v1/positions?group=gps-ops"
curl -F group=meus-sats -F file=@examples/sample-tle.txt http://127.0.0.1:8765/api/v1/elements
```

Veja [`docs/API.md`](docs/API.md) e os clientes em [`examples/`](examples) (Python, Node.js, curl).

## Gerando o .exe

Compile no Windows 10/11 x64 com:

| Ferramenta | Versão | Para quê |
| --- | --- | --- |
| [Python](https://www.python.org/downloads/) | 3.11 – 3.13 (recomendado 3.12), marque “Add to PATH” | app + PyInstaller |
| [Node.js](https://nodejs.org/) | 20 ou 22 LTS | compila a interface web (CesiumJS) |
| [Git](https://git-scm.com/) | qualquer | clonar |
| [Inno Setup 6](https://jrsoftware.org/isinfo.php) | opcional | gera o instalador |

**Um único comando** (PowerShell, na pasta clonada):

```powershell
git clone https://github.com/RegulusAnon/orbitrack-desktop.git
cd orbitrack-desktop
powershell -ExecutionPolicy Bypass -File build.ps1 -OneFile
```

O `build.ps1` cria a `.venv`, instala o `requirements-build.txt`, compila a interface web, roda o PyInstaller, gera o instalador quando o Inno Setup está instalado e executa o autoteste. Resultados em `release\`:

```
release\Orbitrack-1.0.0-windows-x64.zip            build em pasta, compactado
release\Orbitrack-1.0.0-windows-x64-setup.exe      instalador (Inno Setup)
release\Orbitrack-1.0.0-windows-x64-portable.exe   arquivo único (-OneFile)
dist\Orbitrack\Orbitrack.exe                       execução direta
```

**Passo a passo** (o que o script faz):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-build.txt
cd web; npm ci; npm run build; cd ..          # -> web\dist
pyinstaller --noconfirm packaging\orbitrack.spec               # -> dist\Orbitrack\
$env:ORBITRACK_ONEFILE=1; pyinstaller --noconfirm packaging\orbitrack.spec   # -> dist\Orbitrack.exe
iscc /DAppVersion=1.0.0 packaging\installer.iss                # -> release\…-setup.exe
dist\Orbitrack\Orbitrack.exe --self-test --data-dir %TEMP%\ot  # código de saída 0 = OK
```

Observações: o UPX fica desativado de propósito (ele quebra o Qt WebEngine e gera falsos positivos de antivírus). O spec remove módulos Qt não usados (Quick 3D, Charts, Multimedia…). O mesmo `packaging/build.py` gera builds nativos no Linux/macOS para testes.

**Os releases são automáticos**: enviar uma tag `vX.Y.Z` executa o [`.github/workflows/release.yml`](.github/workflows/release.yml) num runner Windows, que gera o instalador, o `.exe` portátil e o ZIP, faz o autoteste e os anexa, com as somas de verificação, a um release no GitHub. Cada push na `main` também gera um ZIP como artefato do CI.

## Executando a partir do código-fonte

```bash
python -m venv .venv && .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements-build.txt
cd web && npm ci && npm run build && cd ..
python -m orbitrack_desktop                            # ou: pip install -e . && orbitrack
pytest                                                 # testes (use QT_QPA_PLATFORM=offscreen em CI/servidores)
```

Para trabalhar na interface, rode `python -m orbitrack_desktop --server-only` e `npm run dev` em `web/` (o Vite encaminha `/api` para a porta 8000 por padrão: `VITE_API_PROXY=http://127.0.0.1:8765 npm run dev`).

## Arquitetura

```
┌──────────────────────────── Orbitrack.exe (um processo) ─────────────────────────────┐
│ Janela Qt (PySide6): menus, diálogos (todos com rodapé), tema/idioma               │
│   └─ QWebEngineView ──HTTP──▶ servidor embutido 127.0.0.1:8765 (FastAPI + uvicorn)  │
│        UI React + CesiumJS        ├─ /            interface web (recursos offline)   │
│        Web Worker: satellite.js   ├─ /api/v1      API REST (posições, passagens…)    │
│                                   ├─ /api/v1/desktop  ponte (tema, idioma)            │
│                                   └─ orbitrack_core: cache SQLite, atualizador       │
│                                      CelesTrak, SGP4/Skyfield, previsão de passagens │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

```
src/orbitrack_desktop/   shell Qt: app.py (CLI/inicialização), server.py, bridge.py, config.py, paths.py
  ui/                    window.py, dialogs.py, widgets.py (Footer), theme.py, i18n.py
src/orbitrack_core/      motor compartilhado com a edição web: api, store, updater, orbit/, sources/
web/                     interface React + TypeScript + CesiumJS (src/components/Footer.tsx, src/lib/desktop.ts)
packaging/               orbitrack.spec (PyInstaller), build.py, installer.iss (Inno Setup), assets/
tests/                   pytest (motor, shell desktop, diálogos)
examples/  docs/  scripts/
```

Mais em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Fontes de dados e precisão

- Elementos orbitais do [CelesTrak](https://celestrak.org/NORAD/elements/) (dados GP públicos), em OMM JSON; nunca baixados de novo em menos de 2 horas ([política de uso](https://celestrak.org/usage-policy.php)).
- O SGP4 tem precisão da ordem de um quilômetro perto da época dos elementos e piora alguns km por dia: ótimo para visualização e planejamento de observações, **não** para evitar colisões.
- O catálogo de demonstração é **sintético** (órbitas representativas, não posições reais), marcado como “demo” e substituído automaticamente pelos dados reais.

## Solução de problemas

| Problema | Solução |
| --- | --- |
| Globo preto / “Visualização 3D indisponível” | Aceite reiniciar com renderização por software, ou defina `software_rendering = true` / execute `Orbitrack.exe --software-rendering`. Comum em VMs e Área de Trabalho Remota. |
| Aviso do SmartScreen | *Mais informações → Executar assim mesmo* (build open-source não assinado), ou compile você mesmo. |
| Antivírus acusa o `.exe` portátil | Falso positivo conhecido em apps PyInstaller autoextraíveis; use o instalador ou o ZIP e confira o SHA-256. |
| Sem dados ao vivo, só “demo” | Verifique o acesso à Internet/proxy para `celestrak.org`; veja `%LOCALAPPDATA%\Orbitrack\logs\orbitrack.log`; *Ferramentas → Atualizar dados dos satélites agora*. |
| Localização/grupos salvos sumiram | Eles ficam associados à porta do servidor; mantenha `api_port` fixo (outro programa pode estar usando a 8765). |
| Recomeçar do zero | Feche o app e apague `%LOCALAPPDATA%\Orbitrack`. |

## Como contribuir

Contribuições são bem-vindas em qualquer um dos cinco idiomas — bugs, funcionalidades, traduções, documentação. Leia o [CONTRIBUTING.md](CONTRIBUTING.md) e o [Código de Conduta](CODE_OF_CONDUCT.md). Segurança: [SECURITY.md](SECURITY.md).

## Licença e créditos

[Licença MIT](LICENSE). Feito com [PySide6/Qt](https://doc.qt.io/qtforpython/) (LGPLv3, ligado dinamicamente), [CesiumJS](https://cesium.com/platform/cesiumjs/) (Apache-2.0), [satellite.js](https://github.com/shashwatak/satellite-js), [Skyfield](https://rhodesmill.org/skyfield/), [python-sgp4](https://github.com/brandon-rhodes/python-sgp4), [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/) (MIT), [PyInstaller](https://pyinstaller.org/) e [Inno Setup](https://jrsoftware.org/isinfo.php). Mapa base: Natural Earth II (domínio público). Dados orbitais: [CelesTrak](https://celestrak.org).

<div align="center"><sub>Powered by Pantheon Team @ 2026</sub></div>
