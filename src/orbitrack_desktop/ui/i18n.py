"""Translations of the Qt shell (menus and dialogs).

The web UI has its own dictionaries (``web/src/i18n``); both follow the same
language, which the user picks in the web UI's Settings tab or the
*View → Language* menu.
"""

from __future__ import annotations

from PySide6.QtCore import QLocale

LANGUAGES = {"en": "English", "pt": "Português", "es": "Español", "fr": "Français", "ru": "Русский"}

_EN = {
    "file": "&File",
    "import_tle": "&Import TLE / OMM file…",
    "open_data_dir": "Open &data folder",
    "quit": "&Quit",
    "view": "&View",
    "theme": "&Theme",
    "theme_system": "System",
    "theme_light": "Light",
    "theme_dark": "Dark",
    "language": "&Language",
    "reload": "&Reload",
    "fullscreen": "&Full screen",
    "zoom_in": "Zoom &in",
    "zoom_out": "Zoom &out",
    "zoom_reset": "Reset &zoom",
    "tools": "&Tools",
    "refresh_data": "&Refresh satellite data now",
    "api_docs": "Local &API documentation",
    "settings": "&Settings…",
    "help": "&Help",
    "about": "&About Orbitrack",
    "docs": "&Documentation",
    "report": "Report an &issue",
    "about_text": (
        "Open-source, self-contained real-time satellite tracker.\n\n"
        "Orbital data: CelesTrak (public GP data). Propagation: SGP4/SDP4 "
        "(satellite.js, python-sgp4, Skyfield). Globe: CesiumJS.\n\n"
        "License: MIT"
    ),
    "local_api": "Local API",
    "data_folder": "Data folder",
    "version": "Version",
    "close": "Close",
    "ok": "OK",
    "cancel": "Cancel",
    "save": "Save",
    "settings_title": "Settings",
    "restart_note": "Changes take effect after restarting Orbitrack.",
    "api_host": "API interface",
    "api_port": "API port",
    "software_rendering": "Software rendering (for VMs / remote desktop)",
    "check_updates": "Download stale data at startup",
    "groups": "Auto-refreshed CelesTrak groups (comma-separated)",
    "refresh_hours": "Refresh interval (hours, min. 2)",
    "imagery": "Base map",
    "admin_token": "Admin token for write API calls (optional)",
    "saved": "Settings saved to {path}.",
    "imported": "{n} satellites imported into group “{g}”.",
    "import_error": "Could not import the file:\n{err}",
    "refresh_started": "Refreshing satellite data in the background…",
    "refresh_done": "Data refresh finished:\n{res}",
    "webgl_title": "3D view unavailable",
    "webgl_text": (
        "The 3D globe could not be started (WebGL is not available).\n\n"
        "Restart Orbitrack with software rendering? This works on virtual "
        "machines and remote desktops but uses more CPU."
    ),
    "restart": "Restart",
    "startup_error": "Orbitrack could not start:\n{err}\n\nLog file: {log}",
    "loading": "Starting Orbitrack…",
}

_PT = {
    "file": "&Arquivo",
    "import_tle": "&Importar arquivo TLE / OMM…",
    "open_data_dir": "Abrir pasta de &dados",
    "quit": "&Sair",
    "view": "&Exibir",
    "theme": "&Tema",
    "theme_system": "Sistema",
    "theme_light": "Claro",
    "theme_dark": "Escuro",
    "language": "&Idioma",
    "reload": "&Recarregar",
    "fullscreen": "&Tela cheia",
    "zoom_in": "&Aumentar zoom",
    "zoom_out": "&Diminuir zoom",
    "zoom_reset": "&Zoom padrão",
    "tools": "&Ferramentas",
    "refresh_data": "&Atualizar dados dos satélites agora",
    "api_docs": "Documentação da &API local",
    "settings": "&Configurações…",
    "help": "Aj&uda",
    "about": "&Sobre o Orbitrack",
    "docs": "&Documentação",
    "report": "Relatar um &problema",
    "about_text": (
        "Rastreador de satélites em tempo real, open-source e autocontido.\n\n"
        "Dados orbitais: CelesTrak (dados GP públicos). Propagação: SGP4/SDP4 "
        "(satellite.js, python-sgp4, Skyfield). Globo: CesiumJS.\n\n"
        "Licença: MIT"
    ),
    "local_api": "API local",
    "data_folder": "Pasta de dados",
    "version": "Versão",
    "close": "Fechar",
    "cancel": "Cancelar",
    "save": "Salvar",
    "settings_title": "Configurações",
    "restart_note": "As alterações valem após reiniciar o Orbitrack.",
    "api_host": "Interface da API",
    "api_port": "Porta da API",
    "software_rendering": "Renderização por software (para VMs / área de trabalho remota)",
    "check_updates": "Baixar dados desatualizados ao iniciar",
    "groups": "Grupos do CelesTrak atualizados automaticamente (separados por vírgula)",
    "refresh_hours": "Intervalo de atualização (horas, mín. 2)",
    "imagery": "Mapa base",
    "admin_token": "Token de administrador para gravação via API (opcional)",
    "saved": "Configurações salvas em {path}.",
    "imported": "{n} satélites importados para o grupo “{g}”.",
    "import_error": "Não foi possível importar o arquivo:\n{err}",
    "refresh_started": "Atualizando os dados dos satélites em segundo plano…",
    "refresh_done": "Atualização concluída:\n{res}",
    "webgl_title": "Visualização 3D indisponível",
    "webgl_text": (
        "Não foi possível iniciar o globo 3D (WebGL indisponível).\n\n"
        "Reiniciar o Orbitrack com renderização por software? Funciona em "
        "máquinas virtuais e áreas de trabalho remotas, mas usa mais CPU."
    ),
    "restart": "Reiniciar",
    "startup_error": "O Orbitrack não pôde iniciar:\n{err}\n\nArquivo de log: {log}",
    "loading": "Iniciando o Orbitrack…",
}

_ES = {
    "file": "&Archivo",
    "import_tle": "&Importar archivo TLE / OMM…",
    "open_data_dir": "Abrir carpeta de &datos",
    "quit": "&Salir",
    "view": "&Ver",
    "theme": "&Tema",
    "theme_system": "Sistema",
    "theme_light": "Claro",
    "theme_dark": "Oscuro",
    "language": "&Idioma",
    "reload": "&Recargar",
    "fullscreen": "&Pantalla completa",
    "zoom_in": "&Acercar",
    "zoom_out": "A&lejar",
    "zoom_reset": "&Zoom predeterminado",
    "tools": "&Herramientas",
    "refresh_data": "&Actualizar datos de satélites ahora",
    "api_docs": "Documentación de la &API local",
    "settings": "&Configuración…",
    "help": "A&yuda",
    "about": "&Acerca de Orbitrack",
    "docs": "&Documentación",
    "report": "Informar de un &problema",
    "about_text": (
        "Rastreador de satélites en tiempo real, de código abierto y autónomo.\n\n"
        "Datos orbitales: CelesTrak (datos GP públicos). Propagación: SGP4/SDP4 "
        "(satellite.js, python-sgp4, Skyfield). Globo: CesiumJS.\n\n"
        "Licencia: MIT"
    ),
    "local_api": "API local",
    "data_folder": "Carpeta de datos",
    "version": "Versión",
    "close": "Cerrar",
    "cancel": "Cancelar",
    "save": "Guardar",
    "settings_title": "Configuración",
    "restart_note": "Los cambios se aplican al reiniciar Orbitrack.",
    "api_host": "Interfaz de la API",
    "api_port": "Puerto de la API",
    "software_rendering": "Renderizado por software (para VM / escritorio remoto)",
    "check_updates": "Descargar datos desactualizados al iniciar",
    "groups": "Grupos de CelesTrak actualizados automáticamente (separados por comas)",
    "refresh_hours": "Intervalo de actualización (horas, mín. 2)",
    "imagery": "Mapa base",
    "admin_token": "Token de administrador para escrituras vía API (opcional)",
    "saved": "Configuración guardada en {path}.",
    "imported": "{n} satélites importados en el grupo «{g}».",
    "import_error": "No se pudo importar el archivo:\n{err}",
    "refresh_started": "Actualizando los datos de satélites en segundo plano…",
    "refresh_done": "Actualización terminada:\n{res}",
    "webgl_title": "Vista 3D no disponible",
    "webgl_text": (
        "No se pudo iniciar el globo 3D (WebGL no disponible).\n\n"
        "¿Reiniciar Orbitrack con renderizado por software? Funciona en "
        "máquinas virtuales y escritorios remotos, pero usa más CPU."
    ),
    "restart": "Reiniciar",
    "startup_error": "Orbitrack no pudo iniciarse:\n{err}\n\nArchivo de registro: {log}",
    "loading": "Iniciando Orbitrack…",
}

_FR = {
    "file": "&Fichier",
    "import_tle": "&Importer un fichier TLE / OMM…",
    "open_data_dir": "Ouvrir le dossier de &données",
    "quit": "&Quitter",
    "view": "&Affichage",
    "theme": "&Thème",
    "theme_system": "Système",
    "theme_light": "Clair",
    "theme_dark": "Sombre",
    "language": "&Langue",
    "reload": "&Recharger",
    "fullscreen": "&Plein écran",
    "zoom_in": "Zoom &avant",
    "zoom_out": "Zoom a&rrière",
    "zoom_reset": "&Zoom par défaut",
    "tools": "&Outils",
    "refresh_data": "&Actualiser les données maintenant",
    "api_docs": "Documentation de l'&API locale",
    "settings": "&Réglages…",
    "help": "A&ide",
    "about": "À &propos d'Orbitrack",
    "docs": "&Documentation",
    "report": "Signaler un &problème",
    "about_text": (
        "Suivi de satellites en temps réel, open source et autonome.\n\n"
        "Données orbitales : CelesTrak (données GP publiques). Propagation : SGP4/SDP4 "
        "(satellite.js, python-sgp4, Skyfield). Globe : CesiumJS.\n\n"
        "Licence : MIT"
    ),
    "local_api": "API locale",
    "data_folder": "Dossier de données",
    "version": "Version",
    "close": "Fermer",
    "cancel": "Annuler",
    "save": "Enregistrer",
    "settings_title": "Réglages",
    "restart_note": "Les modifications prennent effet après redémarrage d'Orbitrack.",
    "api_host": "Interface de l'API",
    "api_port": "Port de l'API",
    "software_rendering": "Rendu logiciel (machines virtuelles / bureau à distance)",
    "check_updates": "Télécharger les données périmées au démarrage",
    "groups": "Groupes CelesTrak actualisés automatiquement (séparés par des virgules)",
    "refresh_hours": "Intervalle d'actualisation (heures, min. 2)",
    "imagery": "Fond de carte",
    "admin_token": "Jeton d'administration pour l'écriture via l'API (facultatif)",
    "saved": "Réglages enregistrés dans {path}.",
    "imported": "{n} satellites importés dans le groupe « {g} ».",
    "import_error": "Impossible d'importer le fichier :\n{err}",
    "refresh_started": "Actualisation des données en arrière-plan…",
    "refresh_done": "Actualisation terminée :\n{res}",
    "webgl_title": "Vue 3D indisponible",
    "webgl_text": (
        "Le globe 3D n'a pas pu démarrer (WebGL indisponible).\n\n"
        "Redémarrer Orbitrack avec le rendu logiciel ? Cela fonctionne sur les "
        "machines virtuelles et bureaux à distance, mais consomme plus de CPU."
    ),
    "restart": "Redémarrer",
    "startup_error": "Orbitrack n'a pas pu démarrer :\n{err}\n\nFichier journal : {log}",
    "loading": "Démarrage d'Orbitrack…",
}

_RU = {
    "file": "&Файл",
    "import_tle": "&Импорт файла TLE / OMM…",
    "open_data_dir": "Открыть папку &данных",
    "quit": "&Выход",
    "view": "&Вид",
    "theme": "&Тема",
    "theme_system": "Системная",
    "theme_light": "Светлая",
    "theme_dark": "Тёмная",
    "language": "&Язык",
    "reload": "&Перезагрузить",
    "fullscreen": "&Полноэкранный режим",
    "zoom_in": "&Увеличить",
    "zoom_out": "&Уменьшить",
    "zoom_reset": "&Обычный масштаб",
    "tools": "&Сервис",
    "refresh_data": "&Обновить данные спутников сейчас",
    "api_docs": "Документация локального &API",
    "settings": "&Настройки…",
    "help": "&Справка",
    "about": "&О программе Orbitrack",
    "docs": "&Документация",
    "report": "Сообщить о &проблеме",
    "about_text": (
        "Открытое автономное приложение для отслеживания спутников в реальном времени.\n\n"
        "Орбитальные данные: CelesTrak (открытые данные GP). Расчёт: SGP4/SDP4 "
        "(satellite.js, python-sgp4, Skyfield). Глобус: CesiumJS.\n\n"
        "Лицензия: MIT"
    ),
    "local_api": "Локальный API",
    "data_folder": "Папка данных",
    "version": "Версия",
    "close": "Закрыть",
    "cancel": "Отмена",
    "save": "Сохранить",
    "settings_title": "Настройки",
    "restart_note": "Изменения вступят в силу после перезапуска Orbitrack.",
    "api_host": "Интерфейс API",
    "api_port": "Порт API",
    "software_rendering": "Программная отрисовка (для ВМ / удалённого рабочего стола)",
    "check_updates": "Загружать устаревшие данные при запуске",
    "groups": "Автообновляемые группы CelesTrak (через запятую)",
    "refresh_hours": "Интервал обновления (часы, мин. 2)",
    "imagery": "Подложка",
    "admin_token": "Токен администратора для записи через API (необязательно)",
    "saved": "Настройки сохранены в {path}.",
    "imported": "Импортировано спутников: {n} в группу «{g}».",
    "import_error": "Не удалось импортировать файл:\n{err}",
    "refresh_started": "Обновление данных спутников в фоновом режиме…",
    "refresh_done": "Обновление завершено:\n{res}",
    "webgl_title": "3D-вид недоступен",
    "webgl_text": (
        "Не удалось запустить 3D-глобус (WebGL недоступен).\n\n"
        "Перезапустить Orbitrack с программной отрисовкой? Это работает на "
        "виртуальных машинах и удалённых рабочих столах, но сильнее нагружает CPU."
    ),
    "restart": "Перезапустить",
    "startup_error": "Не удалось запустить Orbitrack:\n{err}\n\nФайл журнала: {log}",
    "loading": "Запуск Orbitrack…",
}

_DICTS = {"en": _EN, "pt": _PT, "es": _ES, "fr": _FR, "ru": _RU}
_current = "en"


def detect() -> str:
    code = QLocale.system().name()[:2].lower()
    return code if code in _DICTS else "en"


def set_language(code: str) -> None:
    global _current
    _current = code if code in _DICTS else "en"


def current() -> str:
    return _current


def tr(key: str, **kwargs) -> str:
    text = _DICTS[_current].get(key) or _EN.get(key, key)
    return text.format(**kwargs) if kwargs else text
