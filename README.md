# BI Pariwisata Yogyakarta

[![tests](https://github.com/AriesDjae/Analisis_bisnis_pariwisata_BI/actions/workflows/tests.yml/badge.svg)](https://github.com/AriesDjae/Analisis_bisnis_pariwisata_BI/actions/workflows/tests.yml)

Sistem business intelligence untuk data kunjungan dan pendapatan wisata Kota
Yogyakarta: pipeline ETL ke SQLite, lima teknik data mining dan prediksi
(Holt-Winters, K-Means, regresi, variance), dashboard web per peran, dan proyek
Power BI.

Angka dibangun dari data bulanan resmi (`Data/Data_Tambahan_Sesuai_85_93_99.xlsx`)
secara deterministik (seed 42): MAPE kunjungan 7,3%, MAPE pendapatan 14,5%,
R² kanal promosi 0,985. Deret harian, jam, segmen, dan promosi adalah data
sintetis yang dikalibrasi ke total bulanan resmi tersebut.

## Mulai cepat

```bash
pip install -r requirements.txt
python -m etl.etl_job --mode full   # bangun warehouse.db dari Excel anchor
python app/server.py                # dashboard di http://localhost:8000
```

Login demo lokal: `operasional/s1`, `pemasaran/s2`, `keuangan/s3`, `admin/admin`.
Saat di-hosting, password wajib diisi lewat env var (`PW_*`, `SECRET_KEY`);
server menolak start bila masih memakai password demo.

## Dokumentasi

| Berkas | Isi |
|---|---|
| [`README_SISTEM_ETL.md`](README_SISTEM_ETL.md) | Arsitektur ETL + database + dashboard, kontrol akses per peran, auto-update harian, dan tes |
| [`CARA_PAKAI.md`](CARA_PAKAI.md) | Menjalankan `analisis.py` dan membangun proyek Power BI |
| [`render.yaml`](render.yaml) | Deploy dashboard ke Render (blueprint) |

## Struktur

| Folder | Isi |
|---|---|
| `etl/` | Pipeline ETL, simulasi harian, prediksi, akses SQLite |
| `app/` | Dashboard Flask (login peran, template, Chart.js) |
| `analisis.py`, `Analytics/` | Analisis inti dan pembuat output (CSV, chart, docx, pptx, Power BI) |
| `PowerBI-1/` | Snapshot proyek Power BI (`.pbip`); `bikin_powerbi.py` membangun ulang ke `PowerBI/` |
| `Data/`, `Arsip/` | Data sumber dan arsip data BPS mentah |
| `tests/` | Tes pytest (ETL, simulasi, login dan akses per peran) |

## Tes

```bash
pip install -r requirements.txt pytest
python -m pytest -q
```

Tes memakai database sementara (`BI_DB_PATH`), jadi `warehouse.db` lokal tidak
tersentuh. Tes yang sama berjalan di GitHub Actions setiap push.
