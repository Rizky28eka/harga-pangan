"""Command line entry point. Features are not implemented yet."""

from __future__ import annotations

from . import __version__
from .config import Settings


def main() -> int:
    s = Settings.from_env()
    print(f"harga-pangan {__version__}: skeleton only (db={s.db_path}, horizons={s.horizons})")
    return 0
