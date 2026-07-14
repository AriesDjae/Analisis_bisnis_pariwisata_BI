# -*- coding: utf-8 -*-
"""
VISUALISASI I1.2 — Heatmap Kepadatan Jam x Hari (K-Means 3 klaster)

Kebutuhan informasi : I1.2  (kapan jam & hari puncak kunjungan)
Keputusan didukung  : K1.2  (jumlah petugas/fasilitas yang perlu disiapkan)
Metode              : Clustering — K-Means (3 klaster: Sepi / Sedang / Padat)
Output              : Analytics/charts/i12_heatmap_jam.png

Jalankan sendiri:  python viz_i12_heatmap_jam.py
"""
import matplotlib.pyplot as plt
from _common import build_all, style, CH, NAVY, INK

style()
A = build_all()
jam, hari_lbl, heat, lab_jam = A["jam"], A["hari_lbl"], A["heat"], A["lab_jam"]

fig, ax = plt.subplots(figsize=(6.2, 5.2))
im = ax.imshow(heat, aspect="auto", cmap="YlOrRd")
ax.set_xticks(range(7)); ax.set_xticklabels(hari_lbl)
ax.set_yticks(range(len(jam))); ax.set_yticklabels([f"{h:02d}" for h in jam])
for i, l in enumerate(lab_jam):                       # tandai klaster "Padat"
    if l == 2:
        ax.add_patch(plt.Rectangle((-.5, i - .5), 7, 1, fill=False,
                                   edgecolor=NAVY, lw=1.6))
ax.set_title("Heatmap Kepadatan Jam x Hari\n(kotak = klaster 'Padat' hasil K-Means)",
             color=INK, fontweight="bold", fontsize=11, loc="left")
ax.set_xlabel("Hari"); ax.set_ylabel("Jam")
cb = fig.colorbar(im, ax=ax, shrink=.8); cb.set_label("Pengunjung/jam")
fig.tight_layout()
out = f"{CH}/i12_heatmap_jam.png"
fig.savefig(out); plt.close()

r = A["results"]["I1.2"]
print(f"[I1.2] Jam padat = {', '.join(r['jam_padat'])}"
      f" | rata2 padat = {r['rata2_padat']:,}/jam vs sepi = {r['rata2_sepi']:,}/jam")
print("Chart tersimpan ->", out)
