# -*- coding: utf-8 -*-
"""
Lapisan database (SQLite via SQLAlchemy).
Menyediakan engine bersama + helper baca/tulis tabel untuk ETL & dashboard.
"""
import datetime as dt
import pandas as pd
from sqlalchemy import create_engine, text

from . import config

_engine = create_engine(config.DB_URL, future=True)


def engine():
    return _engine


def write_df(df: pd.DataFrame, table: str, if_exists: str = "replace"):
    """Tulis DataFrame ke tabel (default: ganti isi tabel)."""
    df.to_sql(table, _engine, if_exists=if_exists, index=False)


def read_df(query: str, params: dict | None = None) -> pd.DataFrame:
    """Baca hasil query SQL ke DataFrame."""
    with _engine.connect() as con:
        return pd.read_sql(text(query), con, params=params or {})


def read_table(table: str) -> pd.DataFrame:
    return read_df(f"SELECT * FROM {table}")


def table_exists(table: str) -> bool:
    q = "SELECT name FROM sqlite_master WHERE type='table' AND name=:t"
    return not read_df(q, {"t": table}).empty


def log_run(mode: str, rows_added: int, note: str = "",
            metrics: dict | None = None):
    """Catat satu eksekusi ETL ke tabel meta_run (append)."""
    metrics = metrics or {}
    row = pd.DataFrame([{
        "run_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": mode,
        "rows_added": rows_added,
        "mape_visit": metrics.get("mape_visit"),
        "mape_rev": metrics.get("mape_rev"),
        "r2_kanal": metrics.get("r2_kanal"),
        "note": note,
    }])
    write_df(row, "meta_run", if_exists="append")


def last_run() -> dict | None:
    if not table_exists("meta_run"):
        return None
    df = read_df("SELECT * FROM meta_run ORDER BY run_at DESC LIMIT 1")
    return None if df.empty else df.iloc[0].to_dict()
