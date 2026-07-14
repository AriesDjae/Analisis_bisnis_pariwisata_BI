# -*- coding: utf-8 -*-
"""
VISUALISASI I2.1 — Efektivitas Kanal Promosi (Regresi Linier)

Kebutuhan informasi : I2.1  (kanal promosi mana yang paling efektif)
Keputusan didukung  : K2.1  (ke mana anggaran promosi dialokasikan)
Metode              : Estimation — Regresi Linier (Estimasi Kunjungan ~ Biaya per kanal)
                      Slope = tambahan kunjungan per Rp 1 juta biaya promosi.
Output              : Analytics/charts/i21_regresi_kanal.png

Jalankan sendiri:  python viz_i21_regresi_kanal.py
"""
import matplotlib.pyplot as plt
from _common import build_all, style, CH, TEAL, GOLD, CORAL, INK

style()
A = build_all()
coef, rank_kanal = A["coef"], A["rank_kanal"]

fig, ax = plt.subplots(figsize=(7.5, 3.6))
ks = [k for k, _ in rank_kanal]
vs = [coef[k] for k in ks]
cols = [TEAL if i == 0 else GOLD if i < len(ks) - 1 else CORAL for i in range(len(ks))]
b = ax.barh(ks[::-1], vs[::-1], color=cols[::-1])
ax.set_title("Efektivitas Kanal Promosi (Regresi)\nTambahan kunjungan per Rp 1 juta biaya promosi",
             color=INK, fontweight="bold", loc="left", fontsize=11)
for rect, v in zip(b, vs[::-1]):
    ax.text(rect.get_width(), rect.get_y() + rect.get_height() / 2,
            f" {v:,.0f}", va="center", fontsize=9, color=INK)
ax.set_xlabel("Pengunjung / juta Rp"); ax.margins(x=0.14)
fig.tight_layout()
out = f"{CH}/i21_regresi_kanal.png"
fig.savefig(out); plt.close()

r = A["results"]["I2.1"]
print(f"[I2.1] R2 rata2 = {r['r2']} | terbaik = {r['kanal_terbaik']}"
      f" | terlemah = {r['kanal_terlemah']}")
print("      koef/juta Rp:", r["koef_per_juta"])
print("Chart tersimpan ->", out)
