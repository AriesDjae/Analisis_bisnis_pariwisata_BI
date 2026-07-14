# -*- coding: utf-8 -*-
"""
VISUALISASI I3.2 — Anggaran vs Realisasi Biaya (Variance Analysis)

Kebutuhan informasi : I3.2  (kategori biaya mana yang over/hemat dari anggaran)
Keputusan didukung  : K3.2  (prioritas alokasi & efisiensi anggaran)
Metode              : Estimation — Variance Analysis (selisih realisasi vs anggaran)
Output              : Analytics/charts/i32_variance.png

Jalankan sendiri:  python viz_i32_variance.py
"""
import numpy as np
import matplotlib.pyplot as plt
from _common import build_all, style, CH, GREY, TEAL, GOLD, CORAL, INK

style()
A = build_all()
kat, vardf = A["kat"], A["vardf"]

fig, ax = plt.subplots(figsize=(7.8, 3.8))
x = np.arange(len(kat)); w = 0.38
ax.bar(x - w / 2, vardf.Anggaran / 1e9, w, color=GREY, label="Anggaran")
ax.bar(x + w / 2, vardf.Realisasi / 1e9, w, color=TEAL, label="Realisasi")
for i, r in enumerate(vardf.itertuples()):
    c = CORAL if r.Status == "Over Budget" else (TEAL if r.Status == "Hemat" else GOLD)
    ax.text(i, max(r.Anggaran, r.Realisasi) / 1e9, f"{r.Var_pct:+.1f}%\n{r.Status}",
            ha="center", va="bottom", fontsize=8.5, color=c, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels([k.replace("Biaya ", "") for k in kat])
ax.set_ylabel("Rp (miliar)"); ax.margins(y=0.18)
ax.set_title("Anggaran vs Realisasi Biaya (Variance Analysis)",
             color=INK, fontweight="bold", loc="left")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
out = f"{CH}/i32_variance.png"
fig.savefig(out); plt.close()

print("[I3.2] Variance anggaran vs realisasi:")
for d in A["results"]["I3.2"]["detail"]:
    print(f"      - {d['kategori']:<12} {d['var']:+.1f}% ({d['status']})"
          f" | anggaran Rp{d['anggaran']:,} vs realisasi Rp{d['realisasi']:,}")
print("Chart tersimpan ->", out)
