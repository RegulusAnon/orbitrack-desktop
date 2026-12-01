"""PyInstaller entry point (kept outside the package so imports are absolute)."""

import multiprocessing
import sys

from orbitrack_desktop.app import main

if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
