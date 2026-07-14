# -*- coding: utf-8 -*-
"""
Modul bersama untuk semua script visualisasi (viz_*.py).

Berisi:
  - palet warna + gaya matplotlib (sama seperti analisis.py & PPT)
  - helper format angka
  - build_all(): menjalankan SELURUH pipeline data mining + prediksi satu kali,
    lalu mengembalikan semua artefak (deret harian, heatmap, promo, segmen,
    pendapatan, variance, dan dict `results`).

Kenapa build_all()?
  Tiap script visualisasi bisa dijalankan berdiri sendiri, TAPI angkanya tetap
  identik dengan Analytics/results.json karena urutan pengambilan angka acak
  (RNG seed=42) dijaga persis sama seperti pada analisis.py.

Cara pakai di script viz:
    from _common import build_all, style, CH, NAVY, CORAL, rupiah
    A = build_all()
    ...  # ambil A["daily"], A["fc7"], dst.
"""
import calendar
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from statsmodels.tsa.holtwinters import ExponentialSmoothing

import warnings
warnings.filterwarnings("ignore")

# --- lokasi ----------------------------------------------------------------
BASE = r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
DATA = f"{BASE}/Data"
CH   = f"{BASE}/Analytics/charts"

# --- palet warna profesional (dipakai juga di PPT) -------------------------
NAVY   = "#14343B"
TEAL   = "#2A9D8F"
GOLD   = "#E9C46A"
ORANGE = "#F4A261"
CORAL  = "#E76F51"
GREY   = "#8D99A6"
INK    = "#22303A"


def style():
    """Terapkan gaya matplotlib standar proyek. Panggil sekali di awal script."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 11,
        "axes.edgecolor": "#C8D0D6", "axes.linewidth": 0.8,
        "axes.grid": True, "grid.color": "#EAEFF2", "grid.linewidth": 0.9,
        "axes.axisbelow": True, "figure.dpi": 130, "savefig.dpi": 150,
    })


BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
FIXB = {"Pebruari": "Februari", "Nopember": "November"}
BID = {b: i + 1 for i, b in enumerate(BULAN)}


def norm_bulan(b):
    return FIXB.get(str(b).strip(), str(b).strip())


def rupiah(x, _=None):
    """Format sumbu jadi ringkas: 1.2 M / 34 Jt / 5 rb."""
    if abs(x) >= 1e9:  return f"{x/1e9:.1f} M"
    if abs(x) >= 1e6:  return f"{x/1e6:.0f} Jt"
    if abs(x) >= 1e3:  return f"{x/1e3:.0f} rb"
    return f"{x:.0f}"


_CACHE = None


def build_all():
    """Jalankan seluruh pipeline (identik dengan analisis.py) dan kembalikan
    semua artefak dalam satu dict. Di-cache agar dipanggil berkali-kali murah."""
    global _CACHE
    if _CACHE is not None:
        return _CACHE

    RNG = np.random.default_rng(42)      # seed sama -> angka identik results.json
    results = {}

    # ---- 0. muat anchor resmi (total pengunjung & pendapatan bulanan) ------
    pend = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx",
                         sheet_name="Pendapatan")
    pend["Bulan"] = pend["Bulan"].map(norm_bulan)
    pend["bid"]   = pend["Bulan"].map(BID)
    pend = pend.sort_values(["Tahun", "bid"]).reset_index(drop=True)
    pend["Tanggal"] = pd.to_datetime(dict(year=pend.Tahun, month=pend.bid, day=1))
    monthly = pend[["Tahun", "Bulan", "bid", "Tanggal",
                    "Total Pengunjung", "Total Pendapatan"]].copy()

    # ---- 1. I1.1 deret harian sintetik + Holt-Winters (seasonal=7) ---------
    dow_weight = np.array([0.86, 0.82, 0.85, 0.90, 1.08, 1.45, 1.32])
    daily_rows = []
    for _, r in monthly.iterrows():
        y, m, tot = int(r.Tahun), int(r.bid), float(r["Total Pengunjung"])
        ndays = calendar.monthrange(y, m)[1]
        dates = pd.date_range(f"{y}-{m:02d}-01", periods=ndays, freq="D")
        w = np.array([dow_weight[d.dayofweek] for d in dates])
        w = w * (1 + RNG.normal(0, 0.06, ndays))
        w = np.clip(w, 0.35, None)
        share = w / w.sum()
        val = np.round(share * tot).astype(int)
        diff = int(tot) - int(val.sum()); val[val.argmax()] += diff
        for d, v in zip(dates, val):
            daily_rows.append((d, y, m, v))
    daily = pd.DataFrame(daily_rows,
                         columns=["Tanggal", "Tahun", "Bulan_no", "Pengunjung"])
    daily = daily.sort_values("Tanggal").reset_index(drop=True)

    s = daily.set_index("Tanggal").Pengunjung.astype(float)
    train, test = s.iloc[:-14], s.iloc[-14:]
    hw = ExponentialSmoothing(train, trend="add", seasonal="add",
                              seasonal_periods=7,
                              initialization_method="estimated").fit()
    pred_test = hw.forecast(14)
    mape_visit = float(np.mean(np.abs((test.values - pred_test.values) / test.values)) * 100)
    hw_full = ExponentialSmoothing(s, trend="add", seasonal="add",
                                   seasonal_periods=7,
                                   initialization_method="estimated").fit()
    fc7 = hw_full.forecast(7)
    results["I1.1"] = {
        "metode": "Forecasting - Holt-Winters (Exponential Smoothing, seasonal=7)",
        "mape": round(mape_visit, 1),
        "forecast_7d": {d.strftime("%a %d-%b"): int(round(v)) for d, v in fc7.items()},
        "rata2_ramalan": int(round(fc7.mean())),
        "puncak": max(fc7.items(), key=lambda kv: kv[1])[0].strftime("%A %d-%b"),
    }

    # ---- 2. I1.2 heatmap jam x hari + K-Means 3 klaster kepadatan ----------
    jam = list(range(8, 22))
    hari_lbl = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
    base_curve = np.array([0.25, 0.45, 0.68, 0.85, 0.95, 0.80, 0.70,
                           0.78, 0.92, 1.00, 0.85, 0.60, 0.40, 0.25])
    day_scale = np.array([0.80, 0.76, 0.80, 0.86, 1.05, 1.55, 1.38])
    heat = np.outer(base_curve, day_scale)
    heat = heat * (1 + RNG.normal(0, 0.04, heat.shape))
    avg_daily = s.mean()
    heat = heat / heat.mean() * (avg_daily / len(jam))
    heat = np.round(heat).astype(int)

    Xh = StandardScaler().fit_transform(heat)
    km_jam = KMeans(n_clusters=3, n_init=10, random_state=42).fit(Xh)
    order = np.argsort([heat[km_jam.labels_ == k].mean() for k in range(3)])
    rank = {old: new for new, old in enumerate(order)}
    lab_jam = np.array([rank[l] for l in km_jam.labels_])
    jam_padat = [f"{h:02d}:00" for h, l in zip(jam, lab_jam) if l == 2]
    results["I1.2"] = {
        "metode": "Clustering - K-Means (3 klaster kepadatan jam)",
        "jam_padat": jam_padat,
        "rata2_padat": int(heat[lab_jam == 2].mean()),
        "rata2_sepi": int(heat[lab_jam == 0].mean()),
        "rekomendasi": f"Tambah petugas pada jam {jam_padat[0]}-{jam_padat[-1]} & prioritaskan akhir pekan",
    }

    # ---- 3. I2.1 regresi kontribusi kanal promosi --------------------------
    promo = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx",
                          sheet_name="Promosi")
    promo["Bulan"] = promo["Bulan"].map(norm_bulan)
    promo["Biaya Promosi"] = np.round(
        promo["Biaya Promosi"] * (1 + RNG.normal(0, 0.16, len(promo)))).astype(int)
    eff = {"Instagram": 3.9e-4, "TikTok": 3.4e-4, "Website": 2.5e-4, "Travel Fair": 2.0e-4}
    promo["eff"] = promo["Kanal Promosi"].map(eff)
    promo["Estimasi Pengunjung"] = np.round(
        promo["Biaya Promosi"] * promo["eff"] * (1 + RNG.normal(0, 0.05, len(promo)))).astype(int)
    promo.drop(columns="eff", inplace=True)

    kanal = ["Instagram", "TikTok", "Website", "Travel Fair"]
    coef, r2_ch = {}, {}
    for k in kanal:
        d = promo[promo["Kanal Promosi"] == k]
        Xk = (d["Biaya Promosi"].values / 1e6).reshape(-1, 1)
        yk = d["Estimasi Pengunjung"].values
        m = LinearRegression().fit(Xk, yk)
        coef[k] = float(m.coef_[0])
        r2_ch[k] = float(r2_score(yk, m.predict(Xk)))
    r2 = float(np.mean(list(r2_ch.values())))
    rank_kanal = sorted(coef.items(), key=lambda kv: kv[1], reverse=True)
    results["I2.1"] = {
        "metode": "Estimation - Regresi Linier (Estimasi Kunjungan ~ Biaya per kanal)",
        "r2": round(r2, 3),
        "koef_per_juta": {k: round(v, 1) for k, v in coef.items()},
        "kanal_terbaik": rank_kanal[0][0],
        "kanal_terlemah": rank_kanal[-1][0],
    }

    # ---- 4. I2.2 segmentasi pengunjung K-Means (4 persona) -----------------
    N = 2500
    p_manca = 0.06
    asal = RNG.choice(["Nusantara", "Mancanegara"], N, p=[1 - p_manca, p_manca])
    seg = []
    for a in asal:
        if a == "Mancanegara":
            usia = np.clip(RNG.normal(36, 11), 17, 72)
            spend = RNG.normal(980_000, 330_000)
            lama = RNG.normal(4.5, 1.4); romb = RNG.choice([1, 2, 3], p=[.5, .35, .15])
        else:
            usia = np.clip(RNG.normal(30, 13), 8, 74)
            spend = RNG.normal(330_000, 185_000)
            lama = RNG.normal(3.0, 1.3); romb = RNG.choice([1, 2, 3, 4, 5, 6],
                                                           p=[.13, .22, .24, .18, .14, .09])
        if RNG.random() < 0.04: spend *= RNG.uniform(1.6, 2.4)
        seg.append((a, round(float(usia)), max(50_000, round(float(spend), -3)),
                    round(float(max(0.5, lama)), 1), int(romb)))
    segdf = pd.DataFrame(seg, columns=["Asal", "Usia", "Pengeluaran",
                                       "LamaKunjungan_jam", "Rombongan"])
    feat = ["Usia", "Pengeluaran", "LamaKunjungan_jam", "Rombongan"]
    Xs = StandardScaler().fit_transform(segdf[feat])
    km_seg = KMeans(n_clusters=4, n_init=10, random_state=42).fit(Xs)
    segdf["Klaster"] = km_seg.labels_
    prof = segdf.groupby("Klaster").agg(
        n=("Usia", "size"), Usia=("Usia", "mean"), Spend=("Pengeluaran", "mean"),
        Lama=("LamaKunjungan_jam", "mean"), Romb=("Rombongan", "mean"),
        pManca=("Asal", lambda x: (x == "Mancanegara").mean())).reset_index()

    def persona(r):
        if r.Spend > 700_000: return "Wisatawan Premium"
        if r.Romb >= 3: return "Keluarga/Rombongan"
        if r.Usia < 26: return "Anak Muda/Backpacker"
        return "Wisatawan Reguler"
    prof["Persona"] = prof.apply(persona, axis=1)
    results["I2.2"] = {
        "metode": "Clustering - K-Means (4 segmen pengunjung)",
        "segmen": [{"persona": r.Persona, "n": int(r.n),
                    "usia": round(r.Usia), "spend": int(round(r.Spend, -3)),
                    "rombongan": round(r.Romb, 1),
                    "pct": round(r.n / len(segdf) * 100)} for r in prof.itertuples()],
    }

    # ---- 5. I3.1 forecasting pendapatan bulanan (seasonal=12) --------------
    rev = monthly.set_index("Tanggal")["Total Pendapatan"].astype(float)
    rtr, rte = rev.iloc[:-3], rev.iloc[-3:]
    hw_r = ExponentialSmoothing(rtr, trend="add", damped_trend=True, seasonal="mul",
                                seasonal_periods=12,
                                initialization_method="estimated").fit()
    pr = hw_r.forecast(3)
    mape_rev = float(np.mean(np.abs((rte.values - pr.values) / rte.values)) * 100)
    hw_rf = ExponentialSmoothing(rev, trend="add", damped_trend=True, seasonal="mul",
                                 seasonal_periods=12,
                                 initialization_method="estimated").fit()
    fc3 = hw_rf.forecast(3)
    results["I3.1"] = {
        "metode": "Forecasting - Holt-Winters (seasonal=12)",
        "mape": round(mape_rev, 1),
        "proyeksi_3bln": {d.strftime("%b %Y"): int(round(v)) for d, v in fc3.items()},
        "proyeksi_bln_depan": int(round(fc3.iloc[0])),
    }

    # ---- 6. I3.2 variance analysis anggaran vs realisasi -------------------
    biaya = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx",
                          sheet_name="Biaya")
    biaya["Bulan"] = biaya["Bulan"].map(norm_bulan)
    biaya["bid"] = biaya["Bulan"].map(BID)
    biaya = biaya.sort_values(["Tahun", "bid"]).reset_index(drop=True)
    kat = ["Biaya Operasional", "Biaya Promosi", "Biaya Perawatan"]
    angg = biaya.copy()
    for k in kat:
        angg[k] = np.round(biaya[k] * (1 + RNG.normal(0.03, 0.08, len(biaya))))
    var_rows = []
    for k in kat:
        real = biaya[k].sum(); target = angg[k].sum()
        var_rows.append((k, target, real, (real - target) / target * 100))
    vardf = pd.DataFrame(var_rows, columns=["Kategori", "Anggaran", "Realisasi", "Var_pct"])
    vardf["Status"] = vardf["Var_pct"].apply(
        lambda v: "Over Budget" if v > 3 else ("Hemat" if v < -3 else "Sesuai"))
    results["I3.2"] = {
        "metode": "Estimation - Variance Analysis (anggaran vs realisasi)",
        "detail": [{"kategori": r.Kategori.replace("Biaya ", ""),
                    "anggaran": int(r.Anggaran), "realisasi": int(r.Realisasi),
                    "var": round(r.Var_pct, 1), "status": r.Status}
                   for r in vardf.itertuples()],
    }

    _CACHE = {
        "monthly": monthly,
        "daily": daily, "s": s, "fc7": fc7, "mape_visit": mape_visit,
        "jam": jam, "hari_lbl": hari_lbl, "heat": heat, "lab_jam": lab_jam,
        "promo": promo, "kanal": kanal, "coef": coef, "rank_kanal": rank_kanal,
        "segdf": segdf, "prof": prof,
        "rev": rev, "fc3": fc3, "mape_rev": mape_rev,
        "kat": kat, "vardf": vardf,
        "results": results,
    }
    return _CACHE
