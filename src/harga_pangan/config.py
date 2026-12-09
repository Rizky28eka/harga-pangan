"""Configuration read from environment variables (see .env.example)."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    db_path: str = "data/harga_pangan.duckdb"
    horizons: tuple[int, ...] = (1, 7, 28)
    max_gap_days: int = 3
    alert_pct: float = 10.0
    alert_min_gap_days: int = 3

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Settings:
        e = os.environ if env is None else env
        horizons = tuple(int(x) for x in e.get("HARGA_HORIZONS", "1,7,28").split(",") if x.strip())
        if not horizons or any(h <= 0 for h in horizons):
            raise ValueError("HARGA_HORIZONS must be positive integers")
        return cls(
            db_path=e.get("HARGA_DB_PATH", cls.db_path),
            horizons=horizons,
            max_gap_days=int(e.get("HARGA_MAX_GAP_DAYS", cls.max_gap_days)),
            alert_pct=float(e.get("HARGA_ALERT_PCT", cls.alert_pct)),
            alert_min_gap_days=int(e.get("HARGA_ALERT_MIN_GAP_DAYS", cls.alert_min_gap_days)),
        )
