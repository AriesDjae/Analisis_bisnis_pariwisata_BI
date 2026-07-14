# -*- coding: utf-8 -*-
"""
VISUALISASI I2.2 — Segmentasi Pengunjung (K-Means, 4 persona)

Kebutuhan informasi : I2.2  (siapa saja profil/persona pengunjung)
Keputusan didukung  : K2.2  (paket/promosi apa yang diprioritaskan per segmen)
Metode              : Clustering — K-Means (4 klaster berdasar usia, pengeluaran,
                      lama kunjungan, ukuran rombongan)
Output              : Analytics/charts/i22_segmentasi.png

Jalankan sendiri:  python viz_i22_segmentasi.py
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from _common import build_all, style, CH, TEAL, GOLD, ORANGE, CORAL, INK

style()
A = build_all()
segdf, prof = A["segdf"], A["prof"]

fig, ax = plt.subplots(figsize=(7.2, 4.2))
pal = [TEAL, GOLD, ORANGE, CORAL]
for k in range(4):
    d = segdf[segdf.Klaster == k]
    ax.scatter(d.Usia, d.Pengeluaran / 1000, s=14, alpha=.55, color=pal[k],
               label=prof.loc[prof.Klaster == k, "Persona"].values[0])
ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}rb"))
ax.set_xlabel("Usia"); ax.set_ylabel("Pengeluaran / kunjungan")
ax.set_title("Segmentasi Pengunjung (K-Means, 4 persona)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")
fig.tight_layout()
out = f"{CH}/i22_segmentasi.png"
fig.savefig(out); plt.close()

print("[I2.2] Segmen pengunjung:")
for seg in A["results"]["I2.2"]["segmen"]:
    print(f"      - {seg['persona']:<22} {seg['pct']:>2}% | usia ~{seg['usia']}"
          f" | spend ~Rp{seg['spend']:,} | rombongan ~{seg['rombongan']}")
print("Chart tersimpan ->", out)
