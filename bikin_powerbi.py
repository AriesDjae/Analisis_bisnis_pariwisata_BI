# -*- coding: utf-8 -*-
"""
=====================================================================
  SATU PERINTAH untuk membangun ulang seluruh Power BI dari nol.
=====================================================================
Jalankan:   python bikin_powerbi.py

Urutan yang dijalankan otomatis:
  1. analisis.py .................. analisis inti (data mining + prediksi)
                                    -> results.json, charts, dataset sintetik
  2. build_powerbi_data.py ........ ubah hasil jadi CSV bersih -> PowerBI/data/
  3. build_pbip.py ................ bangun proyek Power BI (.pbip) siap dibuka

Setelah selesai, cukup buka:
  PowerBI/BI_Pariwisata_Yogyakarta.pbip   (klik dua kali)
lalu di Power BI Desktop tekan REFRESH bila diminta.

CATATAN: JANGAN buka file .pbit — format itu tidak didukung dan akan
error "file is corrupted". Selalu pakai .pbip.
"""
import subprocess, sys, os, time

BASE = os.path.dirname(os.path.abspath(__file__))
ANALYTICS = os.path.join(BASE, "Analytics")

# (label, script, folder kerja)
LANGKAH = [
    ("Analisis inti (data mining + prediksi)", "analisis.py",           BASE),
    ("Menyiapkan data Power BI (CSV)",         "build_powerbi_data.py",  ANALYTICS),
    ("Membangun proyek Power BI (.pbip)",      "build_pbip.py",          ANALYTICS),
]

def main():
    print("=" * 62)
    print("  MEMBANGUN POWER BI PARIWISATA YOGYAKARTA")
    print("=" * 62)
    t0 = time.time()
    for i, (label, script, cwd) in enumerate(LANGKAH, 1):
        print(f"\n[{i}/{len(LANGKAH)}] {label} ...")
        hasil = subprocess.run([sys.executable, script], cwd=cwd,
                               capture_output=True, text=True)
        if hasil.returncode != 0:
            print(f"    GAGAL menjalankan {script}:")
            print(hasil.stdout[-1500:])
            print(hasil.stderr[-1500:])
            sys.exit(1)
        # tampilkan baris ringkasan terakhir dari tiap script
        baris = [b for b in hasil.stdout.splitlines() if b.strip()]
        for b in baris[-3:]:
            print("    " + b)
    dt = time.time() - t0
    pbip = os.path.join(BASE, "PowerBI", "BI_Pariwisata_Yogyakarta.pbip")
    print("\n" + "=" * 62)
    print(f"  SELESAI dalam {dt:.0f} detik.")
    print("=" * 62)
    print("\n  Buka file ini di Power BI Desktop (klik dua kali):")
    print(f"    {pbip}")
    print("\n  Bila diminta, tekan REFRESH untuk memuat data terbaru.")

if __name__ == "__main__":
    main()
