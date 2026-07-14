# -*- coding: utf-8 -*-
"""
VISUALISASI I3.1 — Proyeksi Pendapatan Bulanan (Holt-Winters, seasonal=12)

Kebutuhan informasi : I3.1  (proyeksi pendapatan bulan-bulan ke depan)
Keputusan didukung  : K3.1  (perencanaan target & arus kas)
Metode              : Forecasting — Holt-Winters (trend damped, seasonal multiplikatif=12)
Output              : Analytics/charts/i31_forecast_pendapatan.png

Jalankan sendiri:  python viz_i31_forecast_pendapatan.py
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from _common import build_all, style, CH, NAVY, CORAL, GREY, INK, rupiah

style()
A = build_all()
rev, fc3 = A["rev"], A["fc3"]

fig, ax = plt.subplots(figsize=(9, 3.7))
ax.plot(rev.index, rev.values, color=NAVY, lw=1.8, marker="o", ms=3, label="Pendapatan aktual")
ax.plot(fc3.index, fc3.values, color=CORAL, lw=2.4, marker="o", ms=6, label="Proyeksi 3 bulan")
ax.axvline(rev.index[-1], color=GREY, ls="--", lw=1)
ax.yaxis.set_major_formatter(FuncFormatter(rupiah))
ax.set_title("Proyeksi Pendapatan Bulanan (Holt-Winters)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=9); ax.set_ylabel("Rp")
fig.tight_layout()
out = f"{CH}/i31_forecast_pendapatan.png"
fig.savefig(out); plt.close()

r = A["results"]["I3.1"]
print(f"[I3.1] MAPE backtest = {r['mape']}% | proyeksi bln depan = Rp{r['proyeksi_bln_depan']:,}")
for bln, v in r["proyeksi_3bln"].items():
    print(f"      {bln}: Rp{v:,}")
print("Chart tersimpan ->", out)
