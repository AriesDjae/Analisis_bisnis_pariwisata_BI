# Proyek BI Pariwisata Yogyakarta — Cara Pakai

## Ingin lihat Power BI (paling gampang)
1. **Klik dua kali `Bikin_PowerBI.bat`** — otomatis menjalankan analisis, menyiapkan
   data, membangun Power BI, lalu membukanya.
2. Di Power BI Desktop, tekan **Refresh** bila diminta.

Atau lewat perintah: `python bikin_powerbi.py`, lalu buka
`PowerBI/BI_Pariwisata_Yogyakarta.pbip`.

> ⚠️ **Buka file `.pbip`, JANGAN `.pbit`.** Format `.pbit` tidak didukung di
> proyek ini dan akan memunculkan error "file is corrupted".

## Isi Power BI (4 halaman)
| Halaman | Menampilkan |
|---------|-------------|
| Overview | KPI total pengunjung, pendapatan, profit, tren |
| Operasional (S1) | Prediksi kunjungan 7 hari (I1.1), kepadatan jam (I1.2) |
| Pemasaran (S2) | Efektivitas kanal promosi (I2.1), segmen pengunjung (I2.2) |
| Keuangan (S3) | Proyeksi pendapatan (I3.1), anggaran vs realisasi (I3.2) |

## Struktur folder
| Lokasi | Isi |
|--------|-----|
| **`analisis.py`** | ⭐ SATU file analisis inti (data mining + prediksi). Jalankan ini untuk semua perhitungan. |
| `bikin_powerbi.py` / `Bikin_PowerBI.bat` | Membangun ulang seluruh Power BI dengan 1 langkah. |
| `Data/` | Sumber data (`Data_Tambahan_...xlsx`) + dataset hasil generate. |
| `Analytics/` | Script pembuat output (CSV, Power BI, docx, pptx) + hasil (`results.json`, `charts/`). |
| `PowerBI/` | Proyek Power BI siap dibuka (`.pbip`) + `data/` (CSV). |
| `Arsip/` | Data mentah BPS asli & foto — tidak dipakai script, hanya arsip sumber. |
| `*.docx`, `*.pptx` | Deliverable tugas akhir. |

## Alur data
```
Data/Data_Tambahan_...xlsx
        │  (analisis.py)
        ▼
Analytics/results.json + charts/  +  Data/Dataset_Sintetik_Granular.xlsx
        │  (build_powerbi_data.py)
        ▼
PowerBI/data/*.csv
        │  (build_pbip.py / build_pbit.py)
        ▼
PowerBI/BI_Pariwisata_Yogyakarta.pbip  ◄── buka di Power BI Desktop
```
