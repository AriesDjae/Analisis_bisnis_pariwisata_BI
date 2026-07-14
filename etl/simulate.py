# -*- coding: utf-8 -*-
"""
Simulasi auto-update harian (mode 'daily').

Dijalankan tiap 00:00 oleh Task Scheduler (atau tombol 'Simulasi Sekarang' di
dashboard). Setiap eksekusi:
  1. Menambah 1 HARI data kunjungan baru (tersimulasi realistis dari pola
     hari-dalam-minggu 8 minggu terakhir + noise) ke fact_kunjungan_harian.
  2. Menghitung ULANG prediksi 7 hari ke depan (Holt-Winters) -> fact_forecast_harian.
  3. Memperbarui KPI terkait + mencatat eksekusi ke meta_run.

Sifatnya idempindependen-per-hari: memakai seed turunan dari tanggal, sehingga
hasil satu tanggal tertentu konsisten bila diulang.
"""
import datetime as dt
import numpy as np
import pandas as pd

from . import db
from .forecast import forecast_harian


def _seed_from_date(d: dt.date) -> int:
    return int(d.strftime("%Y%m%d"))


def simulate_next_day(target_date: dt.date | None = None) -> dict:
    """Tambah satu hari setelah tanggal terakhir di DB. Return ringkasan."""
    daily = db.read_table("fact_kunjungan_harian")
    daily["Tanggal"] = pd.to_datetime(daily["Tanggal"])
    daily = daily.sort_values("Tanggal").reset_index(drop=True)

    last_date = daily["Tanggal"].max().date()
    next_date = target_date or (last_date + dt.timedelta(days=1))
    if next_date <= last_date:
        return {"status": "skip", "alasan": f"tanggal {next_date} sudah ada",
                "last_date": str(last_date)}

    # ------------------------------------------------------------------
    # Nilai tersimulasi realistis, TERKALIBRASI ke distribusi historis nyata,
    # lalu DIBATASI pada envelope wajar agar tidak pernah keluar dari pola.
    # Determinis per-tanggal (seed dari tanggal) -> bisa direproduksi.
    # ------------------------------------------------------------------
    rng = np.random.default_rng(_seed_from_date(next_date))
    dow = next_date.weekday()          # 0=Senin .. 6=Minggu
    month = next_date.month
    hist = daily["Pengunjung"]

    # 1) ekspektasi dasar = rata-rata hari-yang-sama DAN bulan-yang-sama
    #    (menangkap pola mingguan + musiman pariwisata sekaligus, dari data asli).
    same = daily[(daily["Tanggal"].dt.weekday == dow) &
                 (daily["Tanggal"].dt.month == month)]["Pengunjung"]
    same_dow = daily[daily["Tanggal"].dt.weekday == dow]["Pengunjung"]
    if len(same) >= 3:
        base = float(same.mean())
    elif len(same_dow):
        base = float(same_dow.tail(12).mean())
    else:
        base = float(hist.tail(28).mean())

    # 2) tren halus: momentum 28 hari terakhir vs 28 hari sebelumnya (dibatasi ±8%)
    recent = hist.tail(28).mean()
    prev = hist.tail(56).head(28).mean() if len(daily) >= 56 else recent
    trend = float(np.clip((recent / prev) if prev else 1.0, 0.92, 1.08))

    # 3) noise harian wajar (~5%) + kejadian jarang (long weekend / cuaca)
    noise = rng.normal(0, 0.05)
    event, tag = 1.0, "normal"
    roll = rng.random()
    if roll < 0.06:                    # ~6% hari libur/long-weekend -> lonjakan
        event, tag = rng.uniform(1.15, 1.40), "lonjakan (libur/event)"
    elif roll > 0.95:                  # ~5% cuaca buruk -> penurunan
        event, tag = rng.uniform(0.80, 0.92), "penurunan (cuaca)"

    value = base * trend * (1 + noise) * event

    # 4) BATAS WAJAR: kurung pada rentang historis hari-yang-sama.
    #    Lantai = persentil-10; plafon = persentil-95 (+25% ruang utk hari event).
    ref = same_dow if len(same_dow) >= 10 else hist
    lo = float(ref.quantile(0.10)) * 0.90
    hi = float(ref.quantile(0.95)) * 1.25
    value = int(round(np.clip(value, lo, hi)))
    value = max(0, value)

    new_row = pd.DataFrame([{
        "Tanggal": next_date.strftime("%Y-%m-%d"),
        "Tahun": next_date.year, "Bulan_no": next_date.month,
        "Pengunjung": value}])
    db.write_df(new_row, "fact_kunjungan_harian", if_exists="append")

    # recompute forecast 7 hari
    full = db.read_table("fact_kunjungan_harian")
    full["Tanggal"] = pd.to_datetime(full["Tanggal"])
    s = full.sort_values("Tanggal").set_index("Tanggal")["Pengunjung"].astype(float)
    fc, mape = forecast_harian(s, horizon=7, backtest=14)
    fc_df = pd.DataFrame({"Tanggal": [d.strftime("%Y-%m-%d") for d in fc.index],
                          "Pengunjung": [int(round(v)) for v in fc.values]})
    db.write_df(fc_df, "fact_forecast_harian")

    _update_kpi({"rata2_forecast_harian": int(round(fc.mean())),
                 "mape_visit": round(mape, 1) if mape == mape else None})

    metrics = {"mape_visit": round(mape, 1) if mape == mape else None}
    db.log_run("daily", rows_added=1,
               note=f"simulasi {next_date} = {value:,} pengunjung ({tag}); "
                    f"batas wajar {int(lo):,}-{int(hi):,}",
               metrics=metrics)
    return {"status": "ok", "tanggal": str(next_date), "pengunjung": value,
            "jenis_hari": tag, "batas_bawah": int(lo), "batas_atas": int(hi),
            "rata2_forecast_7d": int(round(fc.mean())),
            "mape_visit": round(mape, 1) if mape == mape else None,
            "total_hari": len(full)}


def _update_kpi(updates: dict):
    if not db.table_exists("kpi_overview"):
        return
    kpi = db.read_table("kpi_overview")
    for k, v in updates.items():
        if v is None:
            continue
        kpi.loc[kpi["key"] == k, "value"] = v
    db.write_df(kpi, "kpi_overview")
