"""FastAPI application factory for the embedded local server.

The desktop shell (``orbitrack_desktop``) runs this app with uvicorn on
127.0.0.1 inside the same process; the bundled web UI is served from
``static_dir`` and the REST API from ``/api/v1``.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Sequence
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from . import __version__
from .api import router
from .config import Settings, get_settings
from .sources.celestrak import CelestrakClient
from .store import Store
from .updater import Updater


def create_app(
    settings: Settings | None = None,
    client: CelestrakClient | None = None,
    start_updater: bool = True,
    extra_routers: Sequence[APIRouter] = (),
) -> FastAPI:
    """Build the application.

    Tests inject settings and a fake CelesTrak client; the desktop shell adds
    its own routes through ``extra_routers``.
    """
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        store = Store(settings.db_path)
        updater = Updater(settings, store, client)
        updater.bootstrap()
        app.state.settings = settings
        app.state.store = store
        app.state.updater = updater
        # Event loop of the server, so other threads (e.g. a desktop GUI) can
        # schedule coroutines with asyncio.run_coroutine_threadsafe().
        app.state.loop = asyncio.get_running_loop()
        if start_updater:
            updater.start()
        try:
            yield
        finally:
            await updater.stop()
            store.close()

    app = FastAPI(
        title="Orbitrack API",
        version=__version__,
        description=(
            "Real-time satellite tracking: element sets (OMM/TLE) from CelesTrak, "
            "SGP4/SDP4 propagation, ground tracks and pass predictions."
        ),
        license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
        lifespan=lifespan,
    )
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    for extra in extra_routers:
        app.include_router(extra)

    static_dir = settings.static_dir
    if static_dir and Path(static_dir).is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="ui")
    return app
