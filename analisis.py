# -*- coding: utf-8 -*-
"""
Proyek BI Pariwisata Yogyakarta - Kelompok 1
Implementasi Data Mining (Fase Develop) + integrasi prediksi.

Menjawab catatan dosen: "prediksi dan integrasinya dengan data mining ada di mana saja?"
Setiap metode di bawah dipetakan ke kode kebutuhan informasi (I1.1 s.d. I3.2)
dan menghasilkan luaran yang mendukung keputusan stakeholder (K1.1 s.d. K3.2).

Semua data operasional granular (harian, jam, segmen, anggaran) dibangun sebagai
DATASET SINTETIK TERKALIBRASI: total bulanannya dipaksa konsisten dengan angka resmi
(Open Data Jogja / BPS 2022-2024), sesuai pendekatan hibrida pada dokumen Design.
"""
import json
import calendar
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from statsmodels.tsa.holtwinters import ExponentialSmoothing

import warnings
warnings.filterwarnings("ignore")

RNG = np.random.default_rng(42)
BASE = r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
DATA = f"{BASE}/Data"
CH   = f"{BASE}/Analytics/charts"

# ---- palet warna profesional (dipakai juga di PPT) -------------------------
NAVY   = "#14343B"
TEAL   = "#2A9D8F"
GOLD   = "#E9C46A"
ORANGE = "#F4A261"
CORAL  = "#E76F51"
GREY   = "#8D99A6"
INK    = "#22303A"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": "#C8D0D6", "axes.linewidth": 0.8,
    "axes.grid": True, "grid.color": "#EAEFF2", "grid.linewidth": 0.9,
    "axes.axisbelow": True, "figure.dpi": 130, "savefig.dpi": 150,
})
BULAN = ["Januari","Februari","Maret","April","Mei","Juni","Juli",
         "Agustus","September","Oktober","November","Desember"]
# normalisasi ejaan sumber (Pebruari/Nopember)
FIXB = {"Pebruari":"Februari","Nopember":"November"}
def norm_bulan(b): return FIXB.get(str(b).strip(), str(b).strip())
BID = {b:i+1 for i,b in enumerate(BULAN)}

results = {}   # dikumpulkan lalu ditulis ke JSON untuk mengisi docx/pptx

def rupiah(x, _=None):
    if abs(x) >= 1e9:  return f"{x/1e9:.1f} M"
    if abs(x) >= 1e6:  return f"{x/1e6:.0f} Jt"
    if abs(x) >= 1e3:  return f"{x/1e3:.0f} rb"
    return f"{x:.0f}"

# ===========================================================================
# 0. MUAT DATA ANCHOR RESMI  (total pengunjung bulanan 2022-2024)
# ===========================================================================
pend = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx", sheet_name="Pendapatan")
pend["Bulan"] = pend["Bulan"].map(norm_bulan)
pend["bid"]   = pend["Bulan"].map(BID)
pend = pend.sort_values(["Tahun","bid"]).reset_index(drop=True)
pend["Tanggal"] = pd.to_datetime(dict(year=pend.Tahun, month=pend.bid, day=1))

monthly = pend[["Tahun","Bulan","bid","Tanggal","Total Pengunjung","Total Pendapatan"]].copy()
print("Anchor bulanan:", len(monthly), "bulan |",
      monthly.Tahun.min(), "-", monthly.Tahun.max())

# ===========================================================================
# 1. I1.1  FORECASTING KUNJUNGAN HARIAN 7 HARI (Holt-Winters)
#    -> keputusan K1.1: berapa pengunjung diperkirakan minggu depan
# ===========================================================================
# 1a. bangun deret HARIAN sintetik terkalibrasi (total per bulan = angka resmi)
dow_weight = np.array([0.86,0.82,0.85,0.90,1.08,1.45,1.32])  # Sen..Min, akhir pekan ramai
daily_rows = []
for _, r in monthly.iterrows():
    y, m, tot = int(r.Tahun), int(r.bid), float(r["Total Pengunjung"])
    ndays = calendar.monthrange(y, m)[1]
    dates = pd.date_range(f"{y}-{m:02d}-01", periods=ndays, freq="D")
    w = np.array([dow_weight[d.dayofweek] for d in dates])
    w = w * (1 + RNG.normal(0, 0.06, ndays))          # noise harian ~6%
    w = np.clip(w, 0.35, None)
    share = w / w.sum()
    val = np.round(share * tot).astype(int)
    diff = int(tot) - int(val.sum()); val[val.argmax()] += diff   # kalibrasi tepat
    for d, v in zip(dates, val):
        daily_rows.append((d, y, m, v))
daily = pd.DataFrame(daily_rows, columns=["Tanggal","Tahun","Bulan_no","Pengunjung"])
daily = daily.sort_values("Tanggal").reset_index(drop=True)

# verifikasi kalibrasi
chk = daily.groupby(["Tahun","Bulan_no"]).Pengunjung.sum().reset_index()
chk = chk.merge(monthly, left_on=["Tahun","Bulan_no"], right_on=["Tahun","bid"])
assert (chk.Pengunjung == chk["Total Pengunjung"]).all(), "kalibrasi harian gagal"
print("OK - deret harian terkalibrasi:", len(daily), "hari")

# 1b. backtest Holt-Winters: latih s/d H-14, uji 14 hari terakhir
s = daily.set_index("Tanggal").Pengunjung.astype(float)
train, test = s.iloc[:-14], s.iloc[-14:]
hw = ExponentialSmoothing(train, trend="add", seasonal="add",
                          seasonal_periods=7, initialization_method="estimated").fit()
pred_test = hw.forecast(14)
mape_visit = float(np.mean(np.abs((test.values - pred_test.values)/test.values))*100)

# 1c. model final semua data -> ramalan 7 hari ke depan
hw_full = ExponentialSmoothing(s, trend="add", seasonal="add",
                               seasonal_periods=7, initialization_method="estimated").fit()
fc7 = hw_full.forecast(7)
results["I1.1"] = {
    "metode":"Forecasting - Holt-Winters (Exponential Smoothing, seasonal=7)",
    "mape": round(mape_visit,1),
    "forecast_7d": {d.strftime("%a %d-%b"): int(round(v)) for d,v in fc7.items()},
    "rata2_ramalan": int(round(fc7.mean())),
    "puncak": max(fc7.items(), key=lambda kv: kv[1])[0].strftime("%A %d-%b"),
}
print(f"I1.1 Holt-Winters kunjungan | MAPE backtest = {mape_visit:.1f}%")

# chart I1.1
fig, ax = plt.subplots(figsize=(9,3.7))
hist = s.iloc[-56:]
ax.plot(hist.index, hist.values, color=NAVY, lw=1.6, label="Aktual (8 minggu terakhir)")
ax.plot(fc7.index, fc7.values, color=CORAL, lw=2.4, marker="o", ms=5, label="Prediksi 7 hari")
ax.axvline(s.index[-1], color=GREY, ls="--", lw=1)
ax.yaxis.set_major_formatter(FuncFormatter(rupiah))
ax.set_title("Prediksi Kunjungan Harian 7 Hari ke Depan (Holt-Winters)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_ylabel("Pengunjung/hari")
fig.tight_layout(); fig.savefig(f"{CH}/i11_forecast_harian.png"); plt.close()

# ===========================================================================
# 2. I1.2  CLUSTERING PROFIL JAM PUNCAK (K-Means)
#    -> keputusan K1.2: berapa petugas/fasilitas perlu disiapkan
# ===========================================================================
jam = list(range(8, 22))                          # jam operasional 08:00-21:00
hari_lbl = ["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
# bentuk kurva harian: pagi naik, puncak siang & sore, malam turun
base_curve = np.array([0.25,0.45,0.68,0.85,0.95,0.80,0.70,0.78,0.92,1.00,0.85,0.60,0.40,0.25])
day_scale  = np.array([0.80,0.76,0.80,0.86,1.05,1.55,1.38])   # akhir pekan padat
heat = np.outer(base_curve, day_scale)
heat = heat*(1+RNG.normal(0,0.04,heat.shape))
# skala ke "pengunjung/jam" realistis memakai rata-rata harian
avg_daily = s.mean()
heat = heat/heat.mean()*(avg_daily/len(jam))
heat = np.round(heat).astype(int)
heat_df = pd.DataFrame(heat, index=[f"{h:02d}:00" for h in jam], columns=hari_lbl)

# K-Means: kelompokkan 14 jam menjadi 3 klaster kepadatan
Xh = StandardScaler().fit_transform(heat)
km_jam = KMeans(n_clusters=3, n_init=10, random_state=42).fit(Xh)
order = np.argsort([heat[km_jam.labels_==k].mean() for k in range(3)])
rank  = {old:new for new,old in enumerate(order)}          # 0=Sepi,1=Sedang,2=Padat
lab_jam = np.array([rank[l] for l in km_jam.labels_])
nama_kelas = {0:"Sepi",1:"Sedang",2:"Padat"}
jam_padat = [f"{h:02d}:00" for h,l in zip(jam,lab_jam) if l==2]
results["I1.2"] = {
    "metode":"Clustering - K-Means (3 klaster kepadatan jam)",
    "jam_padat": jam_padat,
    "rata2_padat": int(heat[lab_jam==2].mean()),
    "rata2_sepi":  int(heat[lab_jam==0].mean()),
    "rekomendasi": f"Tambah petugas pada jam {jam_padat[0]}-{jam_padat[-1]} & prioritaskan akhir pekan",
}
print("I1.2 K-Means jam | jam padat:", jam_padat)

# chart I1.2 heatmap
fig, ax = plt.subplots(figsize=(6.2,5.2))
im = ax.imshow(heat, aspect="auto", cmap="YlOrRd")
ax.set_xticks(range(7)); ax.set_xticklabels(hari_lbl)
ax.set_yticks(range(len(jam))); ax.set_yticklabels([f"{h:02d}" for h in jam])
for i,l in enumerate(lab_jam):
    if l==2: ax.add_patch(plt.Rectangle((-.5,i-.5),7,1,fill=False,edgecolor=NAVY,lw=1.6))
ax.set_title("Heatmap Kepadatan Jam x Hari\n(kotak = klaster 'Padat' hasil K-Means)",
             color=INK, fontweight="bold", fontsize=11, loc="left")
ax.set_xlabel("Hari"); ax.set_ylabel("Jam")
cb = fig.colorbar(im, ax=ax, shrink=.8); cb.set_label("Pengunjung/jam")
fig.tight_layout(); fig.savefig(f"{CH}/i12_heatmap_jam.png"); plt.close()

# ===========================================================================
# 3. I2.1  REGRESI KONTRIBUSI KANAL PROMOSI (Estimation - Regresi Berganda)
#    -> keputusan K2.1: kanal promosi mana yang paling efektif
# ===========================================================================
promo = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx", sheet_name="Promosi")
promo["Bulan"] = promo["Bulan"].map(norm_bulan)
# realokasi bauran pemasaran antar bulan (rasional): tiap kanal digeser independen
# agar tidak kolinear sempurna -> regresi berganda jadi bermakna
promo["Biaya Promosi"] = np.round(
    promo["Biaya Promosi"]*(1+RNG.normal(0,0.16,len(promo)))).astype(int)
# efektivitas per rupiah dibuat BERBEDA antar kanal (rasional: konversi tiap kanal beda)
eff = {"Instagram":3.9e-4, "TikTok":3.4e-4, "Website":2.5e-4, "Travel Fair":2.0e-4}
promo["eff"] = promo["Kanal Promosi"].map(eff)
promo["Estimasi Pengunjung"] = np.round(
    promo["Biaya Promosi"]*promo["eff"]*(1+RNG.normal(0,0.05,len(promo)))).astype(int)
promo.drop(columns="eff", inplace=True)

kanal = ["Instagram","TikTok","Website","Travel Fair"]
# Regresi Estimasi Kunjungan ~ Biaya Promosi per kanal.
# Slope = tambahan kunjungan per Rp 1 juta biaya = ukuran efektivitas kanal.
coef, r2_ch = {}, {}
for k in kanal:
    d = promo[promo["Kanal Promosi"]==k]
    Xk = (d["Biaya Promosi"].values/1e6).reshape(-1,1)      # juta rupiah
    yk = d["Estimasi Pengunjung"].values
    m  = LinearRegression().fit(Xk, yk)
    coef[k]  = float(m.coef_[0])
    r2_ch[k] = float(r2_score(yk, m.predict(Xk)))
r2 = float(np.mean(list(r2_ch.values())))
rank_kanal = sorted(coef.items(), key=lambda kv: kv[1], reverse=True)
results["I2.1"] = {
    "metode":"Estimation - Regresi Linier (Estimasi Kunjungan ~ Biaya per kanal)",
    "r2": round(r2,3),
    "koef_per_juta": {k:round(v,1) for k,v in coef.items()},   # pengunjung / juta Rp
    "kanal_terbaik": rank_kanal[0][0],
    "kanal_terlemah": rank_kanal[-1][0],
}
print(f"I2.1 Regresi kanal | R2 rata2={r2:.3f} | terbaik={rank_kanal[0][0]}")

# chart I2.1
fig, ax = plt.subplots(figsize=(7.5,3.6))
ks = [k for k,_ in rank_kanal]; vs = [coef[k] for k in ks]
cols = [TEAL if i==0 else GOLD if i<len(ks)-1 else CORAL for i in range(len(ks))]
b = ax.barh(ks[::-1], vs[::-1], color=cols[::-1])
ax.set_title("Efektivitas Kanal Promosi (Regresi)\nTambahan kunjungan per Rp 1 juta biaya promosi",
             color=INK, fontweight="bold", loc="left", fontsize=11)
for rect,v in zip(b, vs[::-1]):
    ax.text(rect.get_width(), rect.get_y()+rect.get_height()/2,
            f" {v:,.0f}", va="center", fontsize=9, color=INK)
ax.set_xlabel("Pengunjung / juta Rp"); ax.margins(x=0.14)
fig.tight_layout(); fig.savefig(f"{CH}/i21_regresi_kanal.png"); plt.close()

# ===========================================================================
# 4. I2.2  SEGMENTASI PENGUNJUNG (Clustering - K-Means, 4 persona)
#    -> keputusan K2.2: promosi/paket apa yang diprioritaskan
# ===========================================================================
N = 2500
p_manca = 0.06                                   # ~6% mancanegara (sesuai anchor)
asal = RNG.choice(["Nusantara","Mancanegara"], N, p=[1-p_manca,p_manca])
seg = []
for a in asal:
    if a=="Mancanegara":
        usia = np.clip(RNG.normal(36,11),17,72)          # sebaran usia lebih lebar
        spend = RNG.normal(980_000,330_000)              # variasi pengeluaran naik
        lama  = RNG.normal(4.5,1.4); romb = RNG.choice([1,2,3],p=[.5,.35,.15])
    else:
        usia = np.clip(RNG.normal(30,13),8,74)
        spend = RNG.normal(330_000,185_000)
        lama  = RNG.normal(3.0,1.3); romb = RNG.choice([1,2,3,4,5,6],p=[.13,.22,.24,.18,.14,.09])
    # ~4% pengunjung "high spender" acak -> ekor kanan lebih kaya variasi
    if RNG.random() < 0.04: spend *= RNG.uniform(1.6,2.4)
    seg.append((a, round(float(usia)), max(50_000,round(float(spend),-3)),
                round(float(max(0.5,lama)),1), int(romb)))
segdf = pd.DataFrame(seg, columns=["Asal","Usia","Pengeluaran","LamaKunjungan_jam","Rombongan"])
feat = ["Usia","Pengeluaran","LamaKunjungan_jam","Rombongan"]
Xs = StandardScaler().fit_transform(segdf[feat])
km_seg = KMeans(n_clusters=4, n_init=10, random_state=42).fit(Xs)
segdf["Klaster"] = km_seg.labels_
prof = segdf.groupby("Klaster").agg(
    n=("Usia","size"), Usia=("Usia","mean"), Spend=("Pengeluaran","mean"),
    Lama=("LamaKunjungan_jam","mean"), Romb=("Rombongan","mean"),
    pManca=("Asal", lambda x:(x=="Mancanegara").mean())).reset_index()
def persona(r):
    if r.Spend>700_000: return "Wisatawan Premium"
    if r.Romb>=3:       return "Keluarga/Rombongan"
    if r.Usia<26:       return "Anak Muda/Backpacker"
    return "Wisatawan Reguler"
prof["Persona"] = prof.apply(persona, axis=1)
results["I2.2"] = {
    "metode":"Clustering - K-Means (4 segmen pengunjung)",
    "segmen":[{"persona":r.Persona,"n":int(r.n),
               "usia":round(r.Usia), "spend":int(round(r.Spend,-3)),
               "rombongan":round(r.Romb,1),
               "pct":round(r.n/len(segdf)*100)} for r in prof.itertuples()],
}
print("I2.2 K-Means segmen | persona:", list(prof.Persona))

# chart I2.2 scatter
fig, ax = plt.subplots(figsize=(7.2,4.2))
pal = [TEAL,GOLD,ORANGE,CORAL]
for k in range(4):
    d = segdf[segdf.Klaster==k]
    ax.scatter(d.Usia, d.Pengeluaran/1000, s=14, alpha=.55,
               color=pal[k], label=prof.loc[prof.Klaster==k,"Persona"].values[0])
ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:.0f}rb"))
ax.set_xlabel("Usia"); ax.set_ylabel("Pengeluaran / kunjungan")
ax.set_title("Segmentasi Pengunjung (K-Means, 4 persona)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout(); fig.savefig(f"{CH}/i22_segmentasi.png"); plt.close()

# ===========================================================================
# 5. I3.1  FORECASTING PENDAPATAN BULANAN (Holt-Winters, seasonal=12)
#    -> keputusan K3.1: proyeksi pendapatan bulan depan
# ===========================================================================
rev = monthly.set_index("Tanggal")["Total Pendapatan"].astype(float)
rtr, rte = rev.iloc[:-3], rev.iloc[-3:]
hw_r = ExponentialSmoothing(rtr, trend="add", damped_trend=True, seasonal="mul",
                            seasonal_periods=12, initialization_method="estimated").fit()
pr = hw_r.forecast(3)
mape_rev = float(np.mean(np.abs((rte.values-pr.values)/rte.values))*100)
hw_rf = ExponentialSmoothing(rev, trend="add", damped_trend=True, seasonal="mul",
                             seasonal_periods=12, initialization_method="estimated").fit()
fc3 = hw_rf.forecast(3)
results["I3.1"] = {
    "metode":"Forecasting - Holt-Winters (seasonal=12)",
    "mape": round(mape_rev,1),
    "proyeksi_3bln":{d.strftime("%b %Y"): int(round(v)) for d,v in fc3.items()},
    "proyeksi_bln_depan": int(round(fc3.iloc[0])),
}
print(f"I3.1 Holt-Winters pendapatan | MAPE={mape_rev:.1f}%")

# chart I3.1
fig, ax = plt.subplots(figsize=(9,3.7))
ax.plot(rev.index, rev.values, color=NAVY, lw=1.8, marker="o", ms=3, label="Pendapatan aktual")
ax.plot(fc3.index, fc3.values, color=CORAL, lw=2.4, marker="o", ms=6, label="Proyeksi 3 bulan")
ax.axvline(rev.index[-1], color=GREY, ls="--", lw=1)
ax.yaxis.set_major_formatter(FuncFormatter(rupiah))
ax.set_title("Proyeksi Pendapatan Bulanan (Holt-Winters)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=9); ax.set_ylabel("Rp")
fig.tight_layout(); fig.savefig(f"{CH}/i31_forecast_pendapatan.png"); plt.close()

# ===========================================================================
# 6. I3.2  VARIANCE ANALYSIS ANGGARAN vs REALISASI
#    -> keputusan K3.2: prioritas alokasi anggaran
# ===========================================================================
biaya = pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx", sheet_name="Biaya")
biaya["Bulan"] = biaya["Bulan"].map(norm_bulan)
biaya["bid"] = biaya["Bulan"].map(BID)
biaya = biaya.sort_values(["Tahun","bid"]).reset_index(drop=True)
kat = ["Biaya Operasional","Biaya Promosi","Biaya Perawatan"]
# Anggaran (target) sintetik: realisasi +/- deviasi wajar -> ada bulan hemat & over
angg = biaya.copy()
for k in kat:
    angg[k] = np.round(biaya[k]*(1+RNG.normal(0.03,0.08,len(biaya))))
var_rows=[]
for k in kat:
    real = biaya[k].sum(); target = angg[k].sum()
    var_rows.append((k, target, real, (real-target)/target*100))
vardf = pd.DataFrame(var_rows, columns=["Kategori","Anggaran","Realisasi","Var_pct"])
vardf["Status"] = vardf["Var_pct"].apply(
    lambda v: "Over Budget" if v>3 else ("Hemat" if v<-3 else "Sesuai"))
results["I3.2"] = {
    "metode":"Estimation - Variance Analysis (anggaran vs realisasi)",
    "detail":[{"kategori":r.Kategori.replace("Biaya ",""),
               "anggaran":int(r.Anggaran),"realisasi":int(r.Realisasi),
               "var":round(r.Var_pct,1),"status":r.Status} for r in vardf.itertuples()],
}
print("I3.2 Variance | status:", list(vardf.Status))

# chart I3.2
fig, ax = plt.subplots(figsize=(7.8,3.8))
x = np.arange(len(kat)); w=0.38
ax.bar(x-w/2, vardf.Anggaran/1e9, w, color=GREY, label="Anggaran")
ax.bar(x+w/2, vardf.Realisasi/1e9, w, color=TEAL, label="Realisasi")
for i,r in enumerate(vardf.itertuples()):
    c = CORAL if r.Status=="Over Budget" else (TEAL if r.Status=="Hemat" else GOLD)
    ax.text(i, max(r.Anggaran,r.Realisasi)/1e9, f"{r.Var_pct:+.1f}%\n{r.Status}",
            ha="center", va="bottom", fontsize=8.5, color=c, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([k.replace("Biaya ","") for k in kat])
ax.set_ylabel("Rp (miliar)"); ax.margins(y=0.18)
ax.set_title("Anggaran vs Realisasi Biaya (Variance Analysis)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(f"{CH}/i32_variance.png"); plt.close()

# ===========================================================================
# 7. SIMPAN DATASET SINTETIK TERKALIBRASI  +  RINGKASAN HASIL
# ===========================================================================
with pd.ExcelWriter(f"{DATA}/Dataset_Sintetik_Granular.xlsx") as xw:
    daily.to_excel(xw, sheet_name="Kunjungan_Harian", index=False)
    heat_df.assign(Klaster=[nama_kelas[l] for l in lab_jam]).to_excel(
        xw, sheet_name="Kepadatan_Jam")
    promo.to_excel(xw, sheet_name="Promosi_Kanal", index=False)
    segdf.to_excel(xw, sheet_name="Segmen_Pengunjung", index=False)
    angg.rename(columns={k:f"Anggaran {k.split()[-1]}" for k in kat}).to_excel(
        xw, sheet_name="Anggaran_Bulanan", index=False)
print("OK - dataset granular disimpan: Data/Dataset_Sintetik_Granular.xlsx")

# KPI ringkas untuk overview
results["OVERVIEW"] = {
    "total_pengunjung_2024": int(monthly[monthly.Tahun==2024]["Total Pengunjung"].sum()),
    "total_pendapatan_2024": int(monthly[monthly.Tahun==2024]["Total Pendapatan"].sum()),
    "pertumbuhan_yoy_pengunjung": round(
        (monthly[monthly.Tahun==2024]["Total Pengunjung"].sum() /
         monthly[monthly.Tahun==2023]["Total Pengunjung"].sum()-1)*100,1),
    "kanal_teratas": rank_kanal[0][0],
}
with open(f"{BASE}/Analytics/results.json","w",encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("\n=== SELESAI. Ringkasan hasil -> Analytics/results.json ===")
print(json.dumps(results, ensure_ascii=False, indent=2))
