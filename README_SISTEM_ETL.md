# Sistem ETL + Database + Dashboard Lokal — BI Pariwisata Yogyakarta

Menambahkan **pipeline ETL berbasis database, auto-update harian 00:00, dan 3 dashboard
web terpisah per stakeholder** di atas proyek analisis yang sudah ada (`analisis.py`).

Angka pada database **identik** dengan dokumen ADDIE / `results.json` (seed 42,
MAPE kunjungan 7,3% · MAPE pendapatan 14,5% · R² kanal 0,985).

---

## 1. Arsitektur

```
Data/Data_Tambahan_Sesuai_85_93_99.xlsx   (anchor bulanan resmi BPS/Open Data Jogja)
        │
        ▼   etl/pipeline.py  (5 teknik data mining + prediksi)
   ┌─────────────────────────────────────────┐
   │  warehouse.db  (SQLite)                  │  ◄── database berjalan
   │  fact_kunjungan_harian, fact_forecast_*, │
   │  fact_kepadatan_jam, dim_kanal, fact_*,  │
   │  kpi_overview, meta_insight, meta_run    │
   └─────────────────────────────────────────┘
        ▲                         │
        │ auto-update 00:00       │ query
   etl/simulate.py           app/server.py  (Flask, localhost:8000)
   (+1 hari + recompute)          │
        ▲                    ┌────┴─────────────────────────┐
   Task Scheduler Windows    │ 3 dashboard peran + overview │
   (BI_Pariwisata_ETL_Harian)│ login S1 / S2 / S3 / admin   │
                             └──────────────────────────────┘
```

**Dua mode ETL** (`etl/etl_job.py`):
- `full`  — muat penuh dari Excel anchor → membangun ulang seluruh tabel.
- `daily` — simulasi auto-update: menambah **1 hari** data kunjungan baru
  (pola hari-dalam-minggu 8 minggu terakhir + noise) lalu **menghitung ulang**
  prediksi 7 hari (Holt-Winters) dan memperbarui KPI. Dicatat ke `meta_run`.

---

## 2. Cara Menjalankan

### a. Inisialisasi database (sekali)
```powershell
python -m etl.etl_job --mode full
```

### b. Menjalankan dashboard
```powershell
scripts\run_dashboard.bat
```
Buka **http://localhost:8000**. Akun demo:

| Login | Password | Peran | Dashboard penuh |
|---|---|---|---|
| `operasional` | `s1` | S1 Kepala Operasional | 🎯 Operasional (I1.1, I1.2) |
| `pemasaran` | `s2` | S2 Manajer Pemasaran | 📣 Pemasaran (I2.1, I2.2) |
| `keuangan` | `s3` | S3 Manajer Keuangan | 💰 Keuangan (I3.1, I3.2) |
| `admin` | `admin` | Administrator | semua dashboard penuh |

### c. Mengaktifkan auto-update 00:00 (Task Scheduler)
Sudah didaftarkan dengan nama **`BI_Pariwisata_ETL_Harian`**. Bila perlu daftar ulang:
```powershell
powershell -File scripts\install_scheduler.ps1     # daftar/registrasi ulang
powershell -File scripts\uninstall_scheduler.ps1   # hapus
Start-ScheduledTask -TaskName BI_Pariwisata_ETL_Harian   # uji sekarang
Get-ScheduledTaskInfo -TaskName BI_Pariwisata_ETL_Harian # cek status
```

---

## 3. Kontrol Akses Antar-Stakeholder

- Tiap stakeholder login → langsung ke **dashboard penuh miliknya**.
- Membuka dashboard peran lain → hanya **ringkasan garis besar** (kartu insight),
  bukan grafik detail. Ditandai ikon 🔒 di menu.
- `admin` melihat versi penuh semua dashboard.
- **Overview** (KPI + tren + tabel 6 insight) terbuka untuk semua peran.

Contoh: S1 (operasional) membuka menu *Pemasaran* → tampil ringkasan
"Instagram paling efektif…" & "Segmen dominan…", tanpa scatter/tabel penuh.

---

## 4. Simulasi Manual (tanpa menunggu tengah malam)

Tombol **▶ Simulasi Sekarang** di kanan atas tiap halaman memicu `etl daily`:
menambah 1 hari data + memperbarui forecast → grafik & KPI ikut berubah.
Berguna untuk demo saat sidang. Setiap eksekusi tercatat di badge "update terakhir"
dan tabel `meta_run`.

---

## 5. Peta Berkas Baru

| Lokasi | Isi |
|---|---|
| `etl/config.py` | Konstanta & parameter model (identik `analisis.py`) + akun peran. |
| `etl/db.py` | Engine SQLite + helper baca/tulis + log `meta_run`. |
| `etl/forecast.py` | Holt-Winters (dipakai mode full & daily). |
| `etl/pipeline.py` | ETL penuh: Excel → 5 teknik data mining → tabel DB. |
| `etl/simulate.py` | Auto-update harian (append 1 hari + recompute). |
| `etl/etl_job.py` | Entry-point CLI (`--mode full/daily/auto`). |
| `app/server.py` | Server Flask + login peran + kontrol akses. |
| `app/data_access.py` | Query DB → struktur siap-render. |
| `app/templates/` | Halaman login, overview, 3 dashboard, ringkasan. |
| `app/static/` | CSS + Chart.js (offline). |
| `scripts/*.bat`, `scripts/*.ps1` | Launcher dashboard, ETL harian, install scheduler. |
| `warehouse.db` | **Database SQLite** (dihasilkan). |
| `logs/etl.log` | Log eksekusi ETL. |

Proyek analisis lama (`analisis.py`, `Analytics/`, `PowerBI-1/`) **tidak diubah** —
sistem baru ini bekerja berdampingan dan memakai data anchor yang sama.

---

## 6. Fitur Dashboard Tambahan

- **Rincian per destinasi** (Overview): kunjungan & pendapatan 10 destinasi Yogya
  (Malioboro, Prambanan, Parangtritis, Keraton, dll). Dialokasikan dari total resmi
  bulanan secara **terkalibrasi** (jumlah semua destinasi = angka resmi; ada `assert`).
  Pendapatan disebar memakai faktor tarif tiket khas tiap destinasi.
- **Filter interaktif**: periode tahun di Overview (`?tahun=2022/2023/2024/all`);
  jenis hari di Operasional (`?hari=semua/kerja/akhirpekan`) — memfilter tren,
  destinasi, histori, dan kolom heatmap.
- **Panel alert/target** dengan palet status tervalidasi (good/warning/serious/
  critical) + ikon & label (bukan warna saja):
  - Operasional: alert kapasitas — puncak prediksi vs `KAPASITAS_HARIAN`.
  - Keuangan: status tiap kategori anggaran + proyeksi vs target.
  - Overview: pertumbuhan YoY & proyeksi pendapatan vs target.
  Ambang di `etl/config.py` (`KAPASITAS_HARIAN`, `TARGET_YOY`, `TARGET_PENDAPATAN_BULAN`).

### Catatan desain visual
Palet chart **divalidasi** (colorblind-safe & kontras) memakai `dataviz`:
aqua/indigo/terracotta/biru bertema Yogyakarta (alam·batik·candi·langit). Palet lama
(gold/orange) gagal uji kontras & CVD sehingga diganti. Heatmap kepadatan memakai
ramp **satu-hue** (magnitude), garis waktu memakai pasangan tetap aktual vs prediksi.

---

## 7. Kebutuhan Library
```
pandas numpy scikit-learn statsmodels openpyxl sqlalchemy flask
```
(semua sudah terpasang di environment ini.)

---

## 8. Tes
```
pip install -r requirements.txt pytest
python -m pytest -q
```
Tes membangun warehouse di folder sementara (env `BI_DB_PATH`), jadi
`warehouse.db` milik dashboard lokal tidak tersentuh. Yang diuji: kalibrasi deret
harian terhadap total bulanan resmi, simulasi harian (tambah tepat satu hari,
tidak dobel), penolakan kredensial cadangan saat hosting, login per peran,
pembatasan dashboard peran lain, dan parameter `?next=` yang hanya menerima
path lokal. Tes yang sama berjalan di GitHub Actions setiap push.
