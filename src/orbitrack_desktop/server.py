"""Embedded local server: the Orbitrack engine + web UI on 127.0.0.1.

The FastAPI app from :mod:`orbitrack_core` runs with uvicorn in a background
thread of the desktop process. The Qt window displays the UI from it, and the
same server is the *local REST API* other programs can use while the app is
open (``http://127.0.0.1:8765/api/v1``, docs at ``/docs``).
"""

from __future__ import annotations

import logging
import socket
import sys
import threading
import time
from collections.abc import Sequence

import uvicorn
from fastapi import APIRouter

from orbitrack_core.config import Settings
from orbitrack_core.main import create_app

log = logging.getLogger(__name__)


def port_is_free(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sys.platform != "win32":
            # Ignore sockets in TIME_WAIT, like uvicorn itself does.
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((host, port))
        except OSError:
            return False
    return True


def free_port(host: str = "127.0.0.1") -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return sock.getsockname()[1]


class LocalServer:
    """Runs the engine in a daemon thread; ``start()`` blocks until it is ready."""

    def __init__(
        self,
        settings: Settings,
        host: str = "127.0.0.1",
        port: int = 8765,
        extra_routers: Sequence[APIRouter] = (),
        start_updater: bool = True,
    ):
        self.settings = settings
        self.host = host
        # Wait briefly in case a previous instance is still releasing the port.
        deadline = time.monotonic() + 3.0
        while not port_is_free(host, port) and time.monotonic() < deadline:
            time.sleep(0.2)
        if not port_is_free(host, port):
            new_port = free_port(host)
            log.warning("Port %s is busy, using %s instead", port, new_port)
            port = new_port
        self.port = port
        self.app = create_app(settings, start_updater=start_updater, extra_routers=extra_routers)
        # Explicit protocol choices avoid dynamic imports (PyInstaller friendly).
        config = uvicorn.Config(
            self.app,
            host=host,
            port=port,
            loop="asyncio",
            http="h11",
            ws="none",
            lifespan="on",
            log_level="warning",
            access_log=False,
            log_config=None,
        )
        self._server = uvicorn.Server(config)
        self._thread: threading.Thread | None = None

    @property
    def url(self) -> str:
        host = "127.0.0.1" if self.host in ("0.0.0.0", "") else self.host
        return f"http://{host}:{self.port}"

    def start(self, timeout: float = 30.0) -> None:
        self._thread = threading.Thread(target=self._server.run, name="orbitrack-server", daemon=True)
        self._thread.start()
        deadline = time.monotonic() + timeout
        while not self._server.started:
            if not self._thread.is_alive():
                raise RuntimeError("The local server stopped during startup (see the log file)")
            if time.monotonic() > deadline:
                raise TimeoutError("The local server did not start in time")
            time.sleep(0.05)
        log.info("Local server ready at %s", self.url)

    def stop(self, timeout: float = 10.0) -> None:
        self._server.should_exit = True
        if self._thread:
            self._thread.join(timeout)

    @property
    def state(self):
        """FastAPI ``app.state`` (store, updater, settings) once started."""
        return self.app.state
