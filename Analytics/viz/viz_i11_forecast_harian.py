# -*- coding: utf-8 -*-
"""
VISUALISASI I1.1 — Prediksi Kunjungan Harian 7 Hari ke Depan (Holt-Winters)

Kebutuhan informasi : I1.1  (berapa pengunjung diperkirakan minggu depan)
Keputusan didukung  : K1.1  (persiapan operasional harian)
Metode              : Forecasting — Holt-Winters Exponential Smoothing (seasonal=7)
Output              : Analytics/charts/i11_forecast_harian.png

Jalankan sendiri:  python viz_i11_forecast_harian.py
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from _common import build_all, style, CH, NAVY, CORAL, GREY, INK, rupiah

style()
A = build_all()
s, fc7 = A["s"], A["fc7"]

fig, ax = plt.subplots(figsize=(9, 3.7))
hist = s.iloc[-56:]                                   # 8 minggu terakhir
ax.plot(hist.index, hist.values, color=NAVY, lw=1.6, label="Aktual (8 minggu terakhir)")
ax.plot(fc7.index, fc7.values, color=CORAL, lw=2.4, marker="o", ms=5, label="Prediksi 7 hari")
ax.axvline(s.index[-1], color=GREY, ls="--", lw=1)
ax.yaxis.set_major_formatter(FuncFormatter(rupiah))
ax.set_title("Prediksi Kunjungan Harian 7 Hari ke Depan (Holt-Winters)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_ylabel("Pengunjung/hari")
fig.tight_layout()
out = f"{CH}/i11_forecast_harian.png"
fig.savefig(out); plt.close()

r = A["results"]["I1.1"]
print(f"[I1.1] MAPE backtest = {r['mape']}% | rata2 ramalan = {r['rata2_ramalan']:,}/hari"
      f" | puncak = {r['puncak']}")
print("Chart tersimpan ->", out)
