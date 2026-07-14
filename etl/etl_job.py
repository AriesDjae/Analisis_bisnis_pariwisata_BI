# -*- coding: utf-8 -*-
"""
Entry-point ETL. Dipanggil oleh Task Scheduler / tombol dashboard / manual.

Contoh:
    python -m etl.etl_job --mode full     # muat awal penuh dari Excel anchor
    python -m etl.etl_job --mode daily    # simulasi tambah 1 hari + recompute
    python -m etl.etl_job                  # otomatis: full bila DB kosong, else daily

Mode 'daily' aman dijalankan berulang (tiap 00:00). Log tertulis ke logs/etl.log
dan tabel meta_run di database.
"""
import os
import sys
import argparse
import datetime as dt

from . import config as C
from . import db


def _log(msg: str):
    os.makedirs(C.LOG_DIR, exist_ok=True)
    line = f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line)
    with open(os.path.join(C.LOG_DIR, "etl.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(mode: str = "auto") -> dict:
    if mode == "auto":
        mode = "daily" if db.table_exists("fact_kunjungan_harian") else "full"

    if mode == "full":
        from .pipeline import build_full
        _log("Mulai ETL mode=full (muat penuh dari anchor Excel)...")
        metrics = build_full()
        _log(f"Selesai mode=full. MAPE kunjungan={metrics['mape_visit']}%, "
             f"MAPE pendapatan={metrics['mape_rev']}%, R2 kanal={metrics['r2_kanal']}")
        return {"mode": "full", **metrics}

    elif mode == "daily":
        if not db.table_exists("fact_kunjungan_harian"):
            _log("DB belum diinisialisasi -> jalankan 'full' dulu.")
            from .pipeline import build_full
            build_full()
        from .simulate import simulate_next_day
        _log("Mulai ETL mode=daily (simulasi auto-update harian)...")
        res = simulate_next_day()
        _log(f"Selesai mode=daily: {res}")
        return {"mode": "daily", **res}

    raise ValueError(f"mode tidak dikenal: {mode}")


def main():
    ap = argparse.ArgumentParser(description="ETL BI Pariwisata Yogyakarta")
    ap.add_argument("--mode", default="auto", choices=["auto", "full", "daily"],
                    help="full=muat awal, daily=simulasi harian, auto=deteksi otomatis")
    args = ap.parse_args()
    try:
        run(args.mode)
    except Exception as e:  # supaya Task Scheduler mencatat kegagalan
        _log(f"ERROR: {type(e).__name__}: {e}")
        raise


if __name__ == "__main__":
    sys.exit(main())
