import duckdb
import pandas as pd
import pytest

from harga_pangan.config import Settings


def test_defaults():
    s = Settings.from_env({})
    assert s.horizons == (1, 7, 28)
    assert s.max_gap_days == 3


def test_env_override():
    s = Settings.from_env({"HARGA_HORIZONS": "1,14", "HARGA_ALERT_PCT": "15"})
    assert s.horizons == (1, 14)
    assert s.alert_pct == 15.0


def test_invalid_horizon_rejected():
    with pytest.raises(ValueError):
        Settings.from_env({"HARGA_HORIZONS": "0,7"})


def test_core_stack_works_together():
    df = pd.DataFrame({"d": pd.date_range("2026-01-01", periods=3), "price": [10.0, 11.0, 12.0]})
    con = duckdb.connect(":memory:")
    con.register("p", df)
    assert con.execute("select avg(price) from p").fetchone()[0] == 11.0
