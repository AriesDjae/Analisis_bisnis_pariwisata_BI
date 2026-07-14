# -*- coding: utf-8 -*-
"""
Lapisan akses data untuk dashboard: membaca warehouse.db lalu menyusunnya menjadi
struktur ringkas siap-render (untuk KPI card & Chart.js). Tidak ada perhitungan
model di sini — hanya query + bentuk ulang.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from etl import db, config as C


def kpi_dict() -> dict:
    if not db.table_exists("kpi_overview"):
        return {}
    df = db.read_table("kpi_overview")
    return {r.key: {"value": r.value, "label": r.label} for r in df.itertuples()}


def last_update() -> dict:
    lr = db.last_run()
    if not lr:
        return {"run_at": "-", "mode": "-", "note": "belum ada"}
    return lr


def tahun_tersedia() -> list:
    df = db.read_df("SELECT DISTINCT Tahun FROM fact_pendapatan_bulanan ORDER BY Tahun")
    return [int(t) for t in df["Tahun"]]


def overview_data(tahun: str = "all") -> dict:
    kpi = kpi_dict()
    # tren kunjungan bulanan (agregasi harian) + pendapatan bulanan
    daily = db.read_table("fact_kunjungan_harian")
    daily["Tanggal"] = pd.to_datetime(daily["Tanggal"])
    rev = db.read_table("fact_pendapatan_bulanan")
    rev["Tanggal"] = pd.to_datetime(rev["Tanggal"])
    rev = rev.sort_values("Tanggal")
    if tahun != "all":
        y = int(tahun)
        daily = daily[daily["Tanggal"].dt.year == y]
        rev = rev[rev["Tanggal"].dt.year == y]
    m = (daily.set_index("Tanggal")["Pengunjung"].resample("MS").sum().reset_index())
    m = m[m["Pengunjung"] > 0]
    kunj_tren = {"labels": [d.strftime("%b %Y") for d in m["Tanggal"]],
                 "data": [int(v) for v in m["Pengunjung"]]}
    rev_tren = {"labels": [d.strftime("%b %Y") for d in rev["Tanggal"]],
                "data": [int(v) for v in rev["Pendapatan"]]}
    insight = db.read_table("meta_insight").to_dict("records")
    return {"kpi": kpi, "kunj_tren": kunj_tren, "rev_tren": rev_tren,
            "insight": insight, "destinasi": destinasi_data(tahun),
            "alert": overview_alerts(kpi), "tahun": tahun,
            "tahun_opsi": tahun_tersedia()}


def destinasi_data(tahun: str = "all") -> dict:
    """Rincian kunjungan & pendapatan per destinasi (bisa difilter tahun)."""
    if not db.table_exists("fact_destinasi"):
        return {"labels": [], "pengunjung": [], "pendapatan": []}
    d = db.read_table("fact_destinasi")
    if tahun != "all":
        d = d[d["Tahun"] == int(tahun)]
    agg = (d.groupby("Destinasi")[["Pengunjung", "Pendapatan"]].sum()
           .sort_values("Pengunjung", ascending=False).reset_index())
    return {"labels": list(agg["Destinasi"]),
            "pengunjung": [int(v) for v in agg["Pengunjung"]],
            "pendapatan": [int(v) for v in agg["Pendapatan"]]}


def _status(level: str, label: str, text: str) -> dict:
    return {"level": level, "label": label, "text": text,
            "color": C.STATUS_COLOR[level], "ikon": C.STATUS_IKON[level]}


def overview_alerts(kpi: dict) -> list:
    out = []
    yoy = kpi.get("yoy_pengunjung", {}).get("value", 0)
    if yoy >= C.TARGET_YOY:
        out.append(_status("good", "Pertumbuhan di atas target",
                           f"YoY +{yoy}% (target +{C.TARGET_YOY:.0f}%)"))
    else:
        out.append(_status("warning", "Pertumbuhan di bawah target",
                           f"YoY +{yoy}% (target +{C.TARGET_YOY:.0f}%)"))
    proy = kpi.get("proyeksi_pendapatan_bln_depan", {}).get("value", 0)
    if proy >= C.TARGET_PENDAPATAN_BULAN:
        out.append(_status("good", "Proyeksi pendapatan sehat",
                           f"Rp {proy/1e9:.1f} M (target Rp {C.TARGET_PENDAPATAN_BULAN/1e9:.0f} M)"))
    else:
        out.append(_status("serious", "Proyeksi di bawah target",
                           f"Rp {proy/1e9:.1f} M (target Rp {C.TARGET_PENDAPATAN_BULAN/1e9:.0f} M)"))
    return out


def operasional_data(hari: str = "semua") -> dict:
    """I1.1 prediksi harian + I1.2 heatmap jam (data penuh S1).
    hari: 'semua' | 'kerja' (Sen-Jum) | 'akhirpekan' (Sab-Min)."""
    daily = db.read_table("fact_kunjungan_harian")
    daily["Tanggal"] = pd.to_datetime(daily["Tanggal"])
    daily = daily.sort_values("Tanggal")
    dfil = daily
    if hari == "kerja":
        dfil = daily[daily["Tanggal"].dt.weekday < 5]
    elif hari == "akhirpekan":
        dfil = daily[daily["Tanggal"].dt.weekday >= 5]
    hist = dfil.tail(56)                               # 8 periode terakhir (terfilter)
    fc = db.read_table("fact_forecast_harian")
    fc["Tanggal"] = pd.to_datetime(fc["Tanggal"])
    fc = fc.sort_values("Tanggal")
    forecast = {"labels": [d.strftime("%d %b") for d in fc["Tanggal"]],
                "data": [int(v) for v in fc["Pengunjung"]]}
    hist_chart = {"labels": [d.strftime("%d %b") for d in hist["Tanggal"]],
                  "data": [int(v) for v in hist["Pengunjung"]]}

    # kolom heatmap mengikuti filter hari
    hari_kol = C.HARI_LBL
    if hari == "kerja":
        hari_kol = C.HARI_LBL[:5]
    elif hari == "akhirpekan":
        hari_kol = C.HARI_LBL[5:]
    heat = db.read_table("fact_kepadatan_jam")
    jam = sorted(heat["Jam"].unique())
    matrix = []
    for j in jam:
        row = heat[heat["Jam"] == j].set_index("Hari")["Pengunjung"]
        matrix.append([int(row.get(h, 0)) for h in hari_kol])
    klaster = {j: heat[heat["Jam"] == j]["Klaster"].iloc[0] for j in jam}
    jam_padat = [j for j in jam if klaster[j] == "Padat"]
    heat_data = {"jam": jam, "hari": hari_kol, "matrix": matrix,
                 "padat": jam_padat,
                 "klaster": [klaster[j] for j in jam],
                 "total": [int(sum(r)) for r in matrix]}

    # alert kapasitas: bandingkan puncak prediksi 7 hari dengan kapasitas terpasang
    puncak = max(fc["Pengunjung"]) if len(fc) else 0
    rasio = puncak / C.KAPASITAS_HARIAN if C.KAPASITAS_HARIAN else 0
    if rasio >= 1.0:
        al = _status("critical", "Kapasitas terlampaui",
                     f"Puncak prediksi {puncak:,} > kapasitas {C.KAPASITAS_HARIAN:,}/hari. Tambah petugas & buka loket ekstra.")
    elif rasio >= 0.85:
        al = _status("warning", "Mendekati kapasitas",
                     f"Puncak prediksi {puncak:,} ({rasio*100:.0f}% kapasitas). Siapkan petugas cadangan.")
    else:
        al = _status("good", "Kapasitas aman",
                     f"Puncak prediksi {puncak:,} ({rasio*100:.0f}% dari {C.KAPASITAS_HARIAN:,}/hari).")
    return {"forecast": forecast, "hist": hist_chart, "heat": heat_data,
            "kpi": kpi_dict(), "alert": al, "hari": hari,
            "kapasitas": C.KAPASITAS_HARIAN}


def pemasaran_data() -> dict:
    """I2.1 efektivitas kanal + I2.2 segmentasi (data penuh S2)."""
    kanal = db.read_table("dim_kanal").sort_values("Koef_per_juta", ascending=False)
    kanal_chart = {"labels": list(kanal["Kanal"]),
                   "data": [float(v) for v in kanal["Koef_per_juta"]],
                   "r2": [float(v) for v in kanal["R2"]]}
    seg = db.read_table("fact_segmen").sort_values("Pct", ascending=False)
    seg_tbl = seg.to_dict("records")
    seg_pie = {"labels": list(seg["Persona"]), "data": [int(v) for v in seg["Pct"]]}
    pts = db.read_table("fact_segmen_point")
    personas = list(seg["Persona"])
    scatter = {}
    for p in personas:
        d = pts[pts["Persona"] == p]
        scatter[p] = [{"x": int(u), "y": int(s)} for u, s in
                      zip(d["Usia"], d["Pengeluaran"])]
    return {"kanal": kanal_chart, "seg_tbl": seg_tbl, "seg_pie": seg_pie,
            "scatter": scatter, "kpi": kpi_dict()}


def keuangan_data() -> dict:
    """I3.1 proyeksi pendapatan + I3.2 variance (data penuh S3)."""
    rev = db.read_table("fact_pendapatan_bulanan")
    rev["Tanggal"] = pd.to_datetime(rev["Tanggal"]); rev = rev.sort_values("Tanggal")
    fc = db.read_table("fact_forecast_pendapatan")
    fc["Tanggal"] = pd.to_datetime(fc["Tanggal"]); fc = fc.sort_values("Tanggal")
    aktual = {"labels": [d.strftime("%b %Y") for d in rev["Tanggal"]],
              "data": [int(v) for v in rev["Pendapatan"]]}
    proyeksi = {"labels": [d.strftime("%b %Y") for d in fc["Tanggal"]],
                "data": [int(v) for v in fc["Pendapatan"]]}
    var = db.read_table("fact_variance")
    variance = {"labels": list(var["Kategori"]),
                "anggaran": [int(v) for v in var["Anggaran"]],
                "realisasi": [int(v) for v in var["Realisasi"]],
                "tabel": var.to_dict("records")}
    # alert per kategori anggaran (status tervalidasi)
    alerts = []
    for r in var.itertuples():
        if r.Status == "Over Budget":
            alerts.append(_status("critical", f"{r.Kategori}: Over Budget",
                                  f"Realisasi {r.Var_pct:+.1f}% dari anggaran."))
        elif r.Status == "Hemat":
            alerts.append(_status("good", f"{r.Kategori}: Hemat",
                                  f"Realisasi {r.Var_pct:+.1f}% — sisa dana dapat dialihkan ke promosi efektif."))
        else:
            alerts.append(_status("warning", f"{r.Kategori}: Sesuai",
                                  f"Realisasi {r.Var_pct:+.1f}% dari anggaran."))
    proy = kpi_dict().get("proyeksi_pendapatan_bln_depan", {}).get("value", 0)
    if proy < C.TARGET_PENDAPATAN_BULAN:
        alerts.insert(0, _status("serious", "Proyeksi pendapatan di bawah target",
                                 f"Rp {proy/1e9:.1f} M vs target Rp {C.TARGET_PENDAPATAN_BULAN/1e9:.0f} M."))
    return {"aktual": aktual, "proyeksi": proyeksi, "variance": variance,
            "kpi": kpi_dict(), "alerts": alerts}


def summary_cards(role: str) -> list:
    """Ringkasan 'garis besar' untuk cross-access antar peran."""
    if not db.table_exists("meta_insight"):
        return []
    df = db.read_table("meta_insight")
    return df[df["role"] == role].to_dict("records")
