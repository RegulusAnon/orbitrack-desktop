"""Orbitrack Desktop – standalone real-time satellite tracker for Windows.

The application is a Qt (PySide6) shell around:

* ``orbitrack_core`` – element-set cache (SQLite), CelesTrak updater,
  SGP4/SDP4 propagation, pass prediction and a FastAPI REST API;
* the Orbitrack web UI (React + CesiumJS), shown in a Qt WebEngine view and
  served by the embedded local server.
"""

__version__ = "1.0.0"
APP_NAME = "Orbitrack"
ORG_NAME = "Pantheon Team"
#: Mandatory footer shown in every window of the application.
FOOTER_TEXT = "Powered by Pantheon Team @ 2026"
REPO_URL = "https://github.com/RegulusAnon/orbitrack-desktop"
