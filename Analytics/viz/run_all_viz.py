# -*- coding: utf-8 -*-
"""
Jalankan SEMUA visualisasi sekaligus (6 chart) dari satu perintah.

    python run_all_viz.py

Setara memanggil analisis.py untuk bagian charting, tapi tiap chart tetap punya
script sendiri (viz_i11 ... viz_i32) yang bisa dijalankan terpisah.
"""
import runpy

SCRIPTS = [
    "viz_i11_forecast_harian.py",
    "viz_i12_heatmap_jam.py",
    "viz_i21_regresi_kanal.py",
    "viz_i22_segmentasi.py",
    "viz_i31_forecast_pendapatan.py",
    "viz_i32_variance.py",
]

for sc in SCRIPTS:
    print(f"\n=== {sc} ===")
    runpy.run_path(sc, run_name="__main__")

print("\nSelesai. Semua chart -> Analytics/charts/")
