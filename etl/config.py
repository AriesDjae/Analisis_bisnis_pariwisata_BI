# -*- coding: utf-8 -*-
"""
Konfigurasi terpusat untuk pipeline ETL + dashboard BI Pariwisata Yogyakarta.
Nilai-nilai di sini dijaga IDENTIK dengan analisis.py agar angka pada database
konsisten dengan dokumen ADDIE / results.json (seed 42, bobot hari, efektivitas kanal).
"""
import os

# --- lokasi ----------------------------------------------------------------
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "Data")
ANCHOR_XLSX = os.path.join(DATA_DIR, "Data_Tambahan_Sesuai_85_93_99.xlsx")
# BI_DB_PATH memungkinkan tes/CI memakai database sementara tanpa menimpa
# warehouse.db milik dashboard lokal.
DB_PATH = os.getenv("BI_DB_PATH") or os.path.join(BASE, "warehouse.db")
DB_URL = f"sqlite:///{DB_PATH}"
LOG_DIR = os.path.join(BASE, "logs")

# --- reproduktibilitas -----------------------------------------------------
SEED = 42

# --- palet warna (sama dgn analisis.py, dipakai juga di frontend) ----------
NAVY = "#14343B"; TEAL = "#2A9D8F"; GOLD = "#E9C46A"
ORANGE = "#F4A261"; CORAL = "#E76F51"; GREY = "#8D99A6"; INK = "#22303A"

# --- kalender --------------------------------------------------------------
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
FIXB = {"Pebruari": "Februari", "Nopember": "November"}
BID = {b: i + 1 for i, b in enumerate(BULAN)}


def norm_bulan(b):
    return FIXB.get(str(b).strip(), str(b).strip())


# --- parameter model data mining (identik analisis.py) ---------------------
# bobot hari (Sen..Min): akhir pekan lebih ramai
DOW_WEIGHT = [0.86, 0.82, 0.85, 0.90, 1.08, 1.45, 1.32]
# kurva jam operasional 08:00-21:00
BASE_CURVE = [0.25, 0.45, 0.68, 0.85, 0.95, 0.80, 0.70,
              0.78, 0.92, 1.00, 0.85, 0.60, 0.40, 0.25]
DAY_SCALE = [0.80, 0.76, 0.80, 0.86, 1.05, 1.55, 1.38]
JAM_OPS = list(range(8, 22))
HARI_LBL = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
# efektivitas per rupiah tiap kanal (pengunjung / Rp)
EFF_KANAL = {"Instagram": 3.9e-4, "TikTok": 3.4e-4,
             "Website": 2.5e-4, "Travel Fair": 2.0e-4}
KANAL = ["Instagram", "TikTok", "Website", "Travel Fair"]
KATEGORI_BIAYA = ["Biaya Operasional", "Biaya Promosi", "Biaya Perawatan"]

# --- destinasi wisata Yogyakarta -------------------------------------------
# (share kunjungan, faktor harga/tiket relatif). share dijumlah = 1.0.
# Alokasi bulanan DIKALIBRASI agar total per bulan = angka resmi (sama seperti
# pendekatan harian). Faktor harga menyebar pendapatan sesuai tarif tiket khas.
DESTINASI = {
    "Malioboro":            (0.22, 0.70),
    "Keraton Yogyakarta":   (0.10, 0.90),
    "Taman Sari":           (0.08, 0.90),
    "Tugu Pal Putih":       (0.06, 0.40),
    "Candi Prambanan":      (0.15, 1.80),
    "Candi Ratu Boko":      (0.05, 1.60),
    "Pantai Parangtritis":  (0.14, 0.80),
    "Benteng Vredeburg":    (0.06, 0.70),
    "Alun-Alun Kidul":      (0.08, 0.50),
    "Tebing Breksi":        (0.06, 0.90),
}

# --- target & ambang untuk panel alert -------------------------------------
# Palet STATUS tervalidasi (good/warning/serious/critical) + ikon (bukan warna
# saja). Diambil dari referensi dataviz (lolos kontras di light & dark).
STATUS_COLOR = {"good": "#0ca30c", "warning": "#fab219",
                "serious": "#ec835a", "critical": "#d03b3b"}
STATUS_IKON = {"good": "✔", "warning": "▲", "serious": "◆", "critical": "✖"}

KAPASITAS_HARIAN = 48000       # kapasitas layanan/petugas terpasang per hari
TARGET_YOY = 10.0              # target pertumbuhan pengunjung tahunan (%)
TARGET_PENDAPATAN_BULAN = 28_000_000_000  # target pendapatan bulanan (Rp)

# --- akun peran (login dashboard) ------------------------------------------
# Password diambil dari environment variable bila tersedia, dengan cadangan
# sederhana untuk demo lokal. Saat di-hosting, URL-nya publik dan repo ini
# terbuka -> WAJIB set env var di panel hosting; _cek_password_produksi() di
# bawah menolak start bila hosting masih memakai password cadangan.
USERS = {
    "operasional": {"password": os.getenv("PW_OPERASIONAL", "s1"),
                    "role": "S1", "nama": "Kepala Operasional"},
    "pemasaran":   {"password": os.getenv("PW_PEMASARAN", "s2"),
                    "role": "S2", "nama": "Manajer Pemasaran"},
    "keuangan":    {"password": os.getenv("PW_KEUANGAN", "s3"),
                    "role": "S3", "nama": "Manajer Keuangan"},
    "admin":       {"password": os.getenv("PW_ADMIN", "admin"),
                    "role": "ALL", "nama": "Administrator"},
}

_PW_CADANGAN = {"operasional": "s1", "pemasaran": "s2",
                "keuangan": "s3", "admin": "admin"}

_SECRET_CADANGAN = "bi-pariwisata-yogya-lokal-2024"
SECRET_KEY = os.getenv("SECRET_KEY", _SECRET_CADANGAN)


def di_hosting() -> bool:
    """True bila berjalan di platform hosting (bukan laptop)."""
    return bool(os.getenv("RENDER") or os.getenv("PYTHONANYWHERE_DOMAIN"))


def cek_kredensial_produksi():
    """Cegah dashboard publik jalan dengan kredensial cadangan yang ada di repo."""
    if not di_hosting():
        return
    kurang = ["PW_" + u.upper() for u, pw in _PW_CADANGAN.items()
              if USERS[u]["password"] == pw]
    if SECRET_KEY == _SECRET_CADANGAN:
        kurang.append("SECRET_KEY")
    if kurang:
        raise RuntimeError(
            "Menolak start: masih memakai kredensial cadangan yang tertulis di "
            "repo publik. Set environment variable berikut di panel hosting: "
            + ", ".join(kurang))

# peta peran -> halaman dashboard utamanya
ROLE_HOME = {"S1": "operasional", "S2": "pemasaran", "S3": "keuangan", "ALL": "overview"}
