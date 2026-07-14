# -*- coding: utf-8 -*-
"""
Pipeline ETL inti — memuat data anchor resmi (Excel), menjalankan 5 teknik data
mining + prediksi (Holt-Winters, K-Means, Regresi, Variance), lalu MEMUAT hasilnya
ke database SQLite (warehouse.db).

Ini adalah versi 'database-native' dari analisis.py. Angka dijaga konsisten
(seed 42, bobot & parameter identik). Dipakai oleh etl_job.py mode 'full'.
"""
import calendar
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from statsmodels.tsa.holtwinters import ExponentialSmoothing

import warnings
warnings.filterwarnings("ignore")

from . import config as C
from . import db
from .forecast import forecast_harian, forecast_pendapatan


# ---------------------------------------------------------------------------
# EXTRACT — muat anchor bulanan resmi
# ---------------------------------------------------------------------------
def load_monthly(rng):
    pend = pd.read_excel(C.ANCHOR_XLSX, sheet_name="Pendapatan")
    pend["Bulan"] = pend["Bulan"].map(C.norm_bulan)
    pend["bid"] = pend["Bulan"].map(C.BID)
    pend = pend.sort_values(["Tahun", "bid"]).reset_index(drop=True)
    pend["Tanggal"] = pd.to_datetime(dict(year=pend.Tahun, month=pend.bid, day=1))
    return pend[["Tahun", "Bulan", "bid", "Tanggal",
                 "Total Pengunjung", "Total Pendapatan"]].copy()


# ---------------------------------------------------------------------------
# TRANSFORM — bangun deret harian sintetik terkalibrasi (total/bulan = resmi)
# ---------------------------------------------------------------------------
def build_daily(monthly, rng):
    dow = np.array(C.DOW_WEIGHT)
    rows = []
    for _, r in monthly.iterrows():
        y, m, tot = int(r.Tahun), int(r.bid), float(r["Total Pengunjung"])
        ndays = calendar.monthrange(y, m)[1]
        dates = pd.date_range(f"{y}-{m:02d}-01", periods=ndays, freq="D")
        w = np.array([dow[d.dayofweek] for d in dates])
        w = w * (1 + rng.normal(0, 0.06, ndays))
        w = np.clip(w, 0.35, None)
        share = w / w.sum()
        val = np.round(share * tot).astype(int)
        diff = int(tot) - int(val.sum())
        val[val.argmax()] += diff                     # kalibrasi tepat
        for d, v in zip(dates, val):
            rows.append((d, y, m, int(v)))
    daily = pd.DataFrame(rows, columns=["Tanggal", "Tahun", "Bulan_no", "Pengunjung"])
    daily = daily.sort_values("Tanggal").reset_index(drop=True)
    # verifikasi kalibrasi
    chk = daily.groupby(["Tahun", "Bulan_no"]).Pengunjung.sum().reset_index()
    chk = chk.merge(monthly, left_on=["Tahun", "Bulan_no"], right_on=["Tahun", "bid"])
    assert (chk.Pengunjung == chk["Total Pengunjung"]).all(), "kalibrasi harian gagal"
    return daily


def build_kepadatan_jam(daily_series, rng):
    base = np.array(C.BASE_CURVE); dscale = np.array(C.DAY_SCALE)
    heat = np.outer(base, dscale)
    heat = heat * (1 + rng.normal(0, 0.04, heat.shape))
    avg_daily = daily_series.mean()
    heat = heat / heat.mean() * (avg_daily / len(C.JAM_OPS))
    heat = np.round(heat).astype(int)
    # K-Means 3 klaster kepadatan
    Xh = StandardScaler().fit_transform(heat)
    km = KMeans(n_clusters=3, n_init=10, random_state=C.SEED).fit(Xh)
    order = np.argsort([heat[km.labels_ == k].mean() for k in range(3)])
    rank = {old: new for new, old in enumerate(order)}       # 0=Sepi 1=Sedang 2=Padat
    lab = np.array([rank[l] for l in km.labels_])
    nama = {0: "Sepi", 1: "Sedang", 2: "Padat"}
    rows = []
    for i, h in enumerate(C.JAM_OPS):
        for j, hari in enumerate(C.HARI_LBL):
            rows.append((f"{h:02d}:00", hari, int(heat[i, j]), nama[lab[i]]))
    df = pd.DataFrame(rows, columns=["Jam", "Hari", "Pengunjung", "Klaster"])
    jam_padat = [f"{h:02d}:00" for h, l in zip(C.JAM_OPS, lab) if l == 2]
    info = {
        "jam_padat": jam_padat,
        "rata2_padat": int(heat[lab == 2].mean()),
        "rata2_sepi": int(heat[lab == 0].mean()),
    }
    return df, info


def build_promosi(rng):
    promo = pd.read_excel(C.ANCHOR_XLSX, sheet_name="Promosi")
    promo["Bulan"] = promo["Bulan"].map(C.norm_bulan)
    promo["Biaya Promosi"] = np.round(
        promo["Biaya Promosi"] * (1 + rng.normal(0, 0.16, len(promo)))).astype(int)
    promo["eff"] = promo["Kanal Promosi"].map(C.EFF_KANAL)
    promo["Estimasi Pengunjung"] = np.round(
        promo["Biaya Promosi"] * promo["eff"] * (1 + rng.normal(0, 0.05, len(promo)))).astype(int)
    promo.drop(columns="eff", inplace=True)
    coef, r2_ch = {}, {}
    for k in C.KANAL:
        d = promo[promo["Kanal Promosi"] == k]
        Xk = (d["Biaya Promosi"].values / 1e6).reshape(-1, 1)
        yk = d["Estimasi Pengunjung"].values
        m = LinearRegression().fit(Xk, yk)
        coef[k] = float(m.coef_[0]); r2_ch[k] = float(r2_score(yk, m.predict(Xk)))
    r2 = float(np.mean(list(r2_ch.values())))
    rank_kanal = sorted(coef.items(), key=lambda kv: kv[1], reverse=True)
    dim = pd.DataFrame(
        [{"Kanal": k, "Koef_per_juta": round(coef[k], 1),
          "R2": round(r2_ch[k], 3),
          "Biaya_total": int(promo.loc[promo["Kanal Promosi"] == k, "Biaya Promosi"].sum()),
          "Estimasi_total": int(promo.loc[promo["Kanal Promosi"] == k, "Estimasi Pengunjung"].sum())}
         for k in C.KANAL])
    dim = dim.sort_values("Koef_per_juta", ascending=False).reset_index(drop=True)
    info = {"r2": round(r2, 3), "kanal_terbaik": rank_kanal[0][0],
            "kanal_terlemah": rank_kanal[-1][0]}
    return promo.rename(columns={"Kanal Promosi": "Kanal",
                                 "Biaya Promosi": "Biaya",
                                 "Estimasi Pengunjung": "Estimasi"}), dim, info


def build_segmen(rng):
    N = 2500; p_manca = 0.06
    asal = rng.choice(["Nusantara", "Mancanegara"], N, p=[1 - p_manca, p_manca])
    seg = []
    for a in asal:
        if a == "Mancanegara":
            usia = np.clip(rng.normal(36, 11), 17, 72)
            spend = rng.normal(980_000, 330_000)
            lama = rng.normal(4.5, 1.4); romb = rng.choice([1, 2, 3], p=[.5, .35, .15])
        else:
            usia = np.clip(rng.normal(30, 13), 8, 74)
            spend = rng.normal(330_000, 185_000)
            lama = rng.normal(3.0, 1.3)
            romb = rng.choice([1, 2, 3, 4, 5, 6], p=[.13, .22, .24, .18, .14, .09])
        if rng.random() < 0.04:
            spend *= rng.uniform(1.6, 2.4)
        seg.append((a, round(float(usia)), max(50_000, round(float(spend), -3)),
                    round(float(max(0.5, lama)), 1), int(romb)))
    segdf = pd.DataFrame(seg, columns=["Asal", "Usia", "Pengeluaran",
                                       "LamaKunjungan_jam", "Rombongan"])
    feat = ["Usia", "Pengeluaran", "LamaKunjungan_jam", "Rombongan"]
    Xs = StandardScaler().fit_transform(segdf[feat])
    km = KMeans(n_clusters=4, n_init=10, random_state=C.SEED).fit(Xs)
    segdf["Klaster"] = km.labels_
    prof = segdf.groupby("Klaster").agg(
        n=("Usia", "size"), Usia=("Usia", "mean"), Spend=("Pengeluaran", "mean"),
        Lama=("LamaKunjungan_jam", "mean"), Romb=("Rombongan", "mean")).reset_index()

    def persona(r):
        if r.Spend > 700_000: return "Wisatawan Premium"
        if r.Romb >= 3: return "Keluarga/Rombongan"
        if r.Usia < 26: return "Anak Muda/Backpacker"
        return "Wisatawan Reguler"

    prof["Persona"] = prof.apply(persona, axis=1)
    segdf = segdf.merge(prof[["Klaster", "Persona"]], on="Klaster")
    prof_out = pd.DataFrame([{
        "Persona": r.Persona, "n": int(r.n), "Usia": round(r.Usia),
        "Spend": int(round(r.Spend, -3)), "Rombongan": round(r.Romb, 1),
        "Pct": round(r.n / len(segdf) * 100)} for r in prof.itertuples()])
    # sampel titik utk scatter (biar ringan di frontend)
    pts = segdf.sample(min(700, len(segdf)), random_state=C.SEED)[
        ["Usia", "Pengeluaran", "Persona"]].reset_index(drop=True)
    return prof_out, pts


def build_destinasi(monthly, rng):
    """Alokasikan total pengunjung & pendapatan BULANAN resmi ke tiap destinasi.
    Terkalibrasi: jumlah semua destinasi per bulan = angka resmi (tanpa mengarang
    total baru). Pendapatan disebar memakai faktor harga tiket khas tiap destinasi.
    """
    names = list(C.DESTINASI.keys())
    shares = np.array([C.DESTINASI[n][0] for n in names])
    price = np.array([C.DESTINASI[n][1] for n in names])
    rows = []
    for _, r in monthly.iterrows():
        V = int(r["Total Pengunjung"]); R = int(r["Total Pendapatan"])
        # kunjungan: share + noise ringan -> renormalisasi -> kalibrasi tepat ke V
        w = shares * (1 + rng.normal(0, 0.05, len(names)))
        w = np.clip(w, 1e-3, None); w = w / w.sum()
        vis = np.round(w * V).astype(int)
        vis[vis.argmax()] += V - int(vis.sum())
        # pendapatan: kunjungan x faktor harga -> renormalisasi ke R -> kalibrasi
        rw = vis * price
        rev = np.round(rw / rw.sum() * R).astype(int)
        rev[rev.argmax()] += R - int(rev.sum())
        for i, n in enumerate(names):
            rows.append((int(r.Tahun), r.Bulan, int(r.bid),
                         r.Tanggal.strftime("%Y-%m-%d"), n,
                         int(vis[i]), int(rev[i])))
    df = pd.DataFrame(rows, columns=["Tahun", "Bulan", "bid", "Tanggal",
                                     "Destinasi", "Pengunjung", "Pendapatan"])
    # verifikasi kalibrasi
    chk = df.groupby("Tanggal")[["Pengunjung", "Pendapatan"]].sum().reset_index()
    m2 = monthly.assign(Tanggal=monthly.Tanggal.dt.strftime("%Y-%m-%d"))
    chk = chk.merge(m2, on="Tanggal")
    assert (chk.Pengunjung == chk["Total Pengunjung"]).all(), "kalibrasi destinasi (pengunjung) gagal"
    assert (chk.Pendapatan == chk["Total Pendapatan"]).all(), "kalibrasi destinasi (pendapatan) gagal"
    return df


def build_variance(rng):
    biaya = pd.read_excel(C.ANCHOR_XLSX, sheet_name="Biaya")
    biaya["Bulan"] = biaya["Bulan"].map(C.norm_bulan)
    biaya["bid"] = biaya["Bulan"].map(C.BID)
    biaya = biaya.sort_values(["Tahun", "bid"]).reset_index(drop=True)
    kat = C.KATEGORI_BIAYA
    angg = biaya.copy()
    for k in kat:
        angg[k] = np.round(biaya[k] * (1 + rng.normal(0.03, 0.08, len(biaya))))
    rows = []
    for k in kat:
        real = biaya[k].sum(); target = angg[k].sum()
        var = (real - target) / target * 100
        status = "Over Budget" if var > 3 else ("Hemat" if var < -3 else "Sesuai")
        rows.append((k.replace("Biaya ", ""), int(target), int(real),
                     round(var, 1), status))
    return pd.DataFrame(rows, columns=["Kategori", "Anggaran", "Realisasi",
                                       "Var_pct", "Status"])


# ---------------------------------------------------------------------------
# LOAD — jalankan seluruh pipeline & tulis ke database
# ---------------------------------------------------------------------------
def build_full():
    rng = np.random.default_rng(C.SEED)
    monthly = load_monthly(rng)

    # I1.1 harian + forecast 7 hari
    daily = build_daily(monthly, rng)
    s = daily.set_index("Tanggal").Pengunjung.astype(float)
    fc7, mape_visit = forecast_harian(s, horizon=7, backtest=14)

    # I1.2 kepadatan jam
    heat_df, heat_info = build_kepadatan_jam(s, rng)

    # I2.1 promosi
    promo_df, kanal_dim, promo_info = build_promosi(rng)

    # I2.2 segmen
    seg_prof, seg_pts = build_segmen(rng)

    # I3.1 pendapatan + forecast 3 bulan
    rev = monthly.set_index("Tanggal")["Total Pendapatan"].astype(float)
    fc3, mape_rev = forecast_pendapatan(rev, horizon=3, backtest=3)
    rev_df = monthly[["Tanggal", "Tahun", "Bulan", "Total Pendapatan"]].rename(
        columns={"Total Pendapatan": "Pendapatan"})
    rev_df["Tanggal"] = rev_df["Tanggal"].dt.strftime("%Y-%m-%d")

    # I3.2 variance
    var_df = build_variance(rng)

    # Destinasi (alokasi bulanan terkalibrasi)
    dest_df = build_destinasi(monthly, rng)

    # --- tulis tabel fakta ---
    d_out = daily.copy(); d_out["Tanggal"] = d_out["Tanggal"].dt.strftime("%Y-%m-%d")
    db.write_df(d_out, "fact_kunjungan_harian")
    db.write_df(_fc_to_df(fc7), "fact_forecast_harian")
    db.write_df(heat_df, "fact_kepadatan_jam")
    p_out = promo_df.copy()
    db.write_df(p_out, "fact_promosi")
    db.write_df(kanal_dim, "dim_kanal")
    db.write_df(seg_prof, "fact_segmen")
    db.write_df(seg_pts, "fact_segmen_point")
    db.write_df(rev_df, "fact_pendapatan_bulanan")
    db.write_df(_fc_rev_to_df(fc3), "fact_forecast_pendapatan")
    db.write_df(var_df, "fact_variance")
    db.write_df(dest_df, "fact_destinasi")

    # --- KPI overview ---
    kpi = _build_kpi(monthly, promo_info, mape_visit, mape_rev, fc7, fc3,
                     heat_info, promo_df, kanal_dim)
    db.write_df(kpi, "kpi_overview")

    # --- ringkasan insight (utk kartu 'garis besar' cross-access) ---
    insight = _build_insight(mape_visit, heat_info, promo_info, seg_prof,
                             mape_rev, fc3, var_df, fc7, kanal_dim)
    db.write_df(insight, "meta_insight")

    metrics = {"mape_visit": round(mape_visit, 1), "mape_rev": round(mape_rev, 1),
               "r2_kanal": promo_info["r2"]}
    db.log_run("full", rows_added=len(daily),
               note="muat penuh dari anchor Excel", metrics=metrics)
    return metrics


def _fc_to_df(fc):
    return pd.DataFrame({"Tanggal": [d.strftime("%Y-%m-%d") for d in fc.index],
                         "Pengunjung": [int(round(v)) for v in fc.values]})


def _fc_rev_to_df(fc):
    return pd.DataFrame({"Tanggal": [d.strftime("%Y-%m-%d") for d in fc.index],
                         "Pendapatan": [int(round(v)) for v in fc.values]})


def _build_kpi(monthly, promo_info, mape_visit, mape_rev, fc7, fc3,
               heat_info, promo_df, kanal_dim):
    p2024 = int(monthly[monthly.Tahun == 2024]["Total Pengunjung"].sum())
    r2024 = int(monthly[monthly.Tahun == 2024]["Total Pendapatan"].sum())
    p2023 = int(monthly[monthly.Tahun == 2023]["Total Pengunjung"].sum())
    yoy = round((p2024 / p2023 - 1) * 100, 1)
    rows = [
        ("total_pengunjung_2024", p2024, "Total pengunjung 2024"),
        ("total_pendapatan_2024", r2024, "Total pendapatan 2024 (Rp)"),
        ("yoy_pengunjung", yoy, "Pertumbuhan pengunjung YoY (%)"),
        ("kanal_teratas_koef", float(kanal_dim.iloc[0].Koef_per_juta),
         f"Efektivitas {kanal_dim.iloc[0].Kanal} (pengunjung/juta)"),
        ("rata2_forecast_harian", int(round(fc7.mean())),
         "Rata-rata prediksi kunjungan/hari (7 hari)"),
        ("proyeksi_pendapatan_bln_depan", int(round(fc3.iloc[0])),
         "Proyeksi pendapatan bulan depan (Rp)"),
        ("mape_visit", round(mape_visit, 1), "MAPE prediksi kunjungan (%)"),
        ("mape_rev", round(mape_rev, 1), "MAPE prediksi pendapatan (%)"),
        ("r2_kanal", promo_info["r2"], "R² regresi kanal"),
    ]
    return pd.DataFrame(rows, columns=["key", "value", "label"])


def _build_insight(mape_visit, heat_info, promo_info, seg_prof, mape_rev, fc3,
                   var_df, fc7, kanal_dim):
    puncak = max(fc7.items(), key=lambda kv: kv[1])[0].strftime("%A")
    top_seg = seg_prof.sort_values("Pct", ascending=False).iloc[0]
    hemat = ", ".join(var_df[var_df.Status == "Hemat"].Kategori.tolist()) or "-"
    rows = [
        ("S1", "I1.1", "Prediksi Kunjungan 7 Hari",
         f"Rata-rata {int(round(fc7.mean())):,} pengunjung/hari, puncak {puncak}. MAPE {mape_visit:.1f}%."),
        ("S1", "I1.2", "Jam Padat",
         f"Jam padat {heat_info['jam_padat'][0]}–{heat_info['jam_padat'][-1]}, "
         f"~{heat_info['rata2_padat']:,}/jam (vs sepi ~{heat_info['rata2_sepi']:,})."),
        ("S2", "I2.1", "Kanal Promosi Terbaik",
         f"{promo_info['kanal_terbaik']} paling efektif "
         f"({kanal_dim.iloc[0].Koef_per_juta:.0f} pengunjung/juta). R² {promo_info['r2']}."),
        ("S2", "I2.2", "Segmen Dominan",
         f"Persona terbesar: {top_seg.Persona} ({int(top_seg.Pct)}%)."),
        ("S3", "I3.1", "Proyeksi Pendapatan",
         f"Bulan depan ≈ Rp {fc3.iloc[0]/1e9:.1f} M. MAPE {mape_rev:.1f}%."),
        ("S3", "I3.2", "Status Anggaran",
         f"Kategori hemat: {hemat}."),
    ]
    return pd.DataFrame(rows, columns=["role", "kode", "judul", "ringkas"])
