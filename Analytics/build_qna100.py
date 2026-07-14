# -*- coding: utf-8 -*-
"""
100 Antisipasi Pertanyaan Penguji + materi jawaban.
Proyek BI Pariwisata Yogyakarta (Kelompok 1, ADDIE).
Output: 100_Pertanyaan_Penguji_Kelompok1.docx (root proyek)
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "100_Pertanyaan_Penguji_Kelompok1.docx")

NAVY  = RGBColor(0x1B, 0x2A, 0x4A)
TEAL  = RGBColor(0x0F, 0x76, 0x6E)
GOLD  = RGBColor(0xB8, 0x86, 0x0B)
CORAL = RGBColor(0xC0, 0x39, 0x2B)
GREY  = RGBColor(0x55, 0x55, 0x55)

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear")
    sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)

def h_title(text, sub=None):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = NAVY
    if sub:
        p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(sub); r2.font.size = Pt(12); r2.font.color.rgb = GREY

def section(text, color=TEAL):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(16)
    r = p.add_run(text); r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = color
    pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2"); bottom.set(qn("w:color"), "0F766E")
    pbdr.append(bottom); pPr.append(pbdr)

N = [0]
def qna(q, a_lines, tip=None):
    N[0] += 1
    pq = doc.add_paragraph(); pq.paragraph_format.space_before = Pt(9)
    rn = pq.add_run(f"{N[0]}. "); rn.font.bold = True; rn.font.color.rgb = TEAL; rn.font.size = Pt(11)
    rq = pq.add_run(q); rq.font.bold = True; rq.font.color.rgb = NAVY; rq.font.size = Pt(11)
    pa = doc.add_paragraph(); pa.paragraph_format.left_indent = Inches(0.28)
    ra = pa.add_run("J: "); ra.font.bold = True; ra.font.color.rgb = TEAL
    first = True
    for line in a_lines:
        if first:
            ra2 = pa.add_run(line); ra2.font.size = Pt(10.5); first = False
        else:
            b = doc.add_paragraph(); b.paragraph_format.left_indent = Inches(0.5)
            rb = b.add_run("• " + line); rb.font.size = Pt(10)
    if tip:
        pt = doc.add_paragraph(); pt.paragraph_format.left_indent = Inches(0.28)
        rt = pt.add_run("Kunci: " + tip)
        rt.font.italic = True; rt.font.size = Pt(9); rt.font.color.rgb = GOLD

# ===================== SAMPUL =====================
for _ in range(4): doc.add_paragraph()
h_title("100 PERTANYAAN PENGUJI", "Bank Soal & Materi Jawaban untuk Sidang / Presentasi")
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Proyek Business Intelligence (Metode ADDIE)")
r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = TEAL
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('"BI untuk Pemantauan Kunjungan, Pendapatan & Efektivitas\nPromosi Destinasi Wisata Yogyakarta"')
r.font.size = Pt(12); r.font.color.rgb = GREY
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("\nKelompok 1 — Informatika UII   |   Dosen: Kholid Haryono")
r.font.size = Pt(11); r.font.color.rgb = NAVY

doc.add_paragraph()
tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
c = tbl.rows[0].cells[0]; shade(c, "F3F6FB"); c.width = Inches(6.2)
rr = c.paragraphs[0].add_run("ANGKA KUNCI — WAJIB HAFAL")
rr.font.bold = True; rr.font.color.rgb = NAVY; rr.font.size = Pt(11)
for line in [
    "MAPE kunjungan (Holt-Winters): 7,3%  |  MAPE pendapatan: 14,5%",
    "R² regresi promosi: 0,985  |  Kanal terbaik: Instagram (402,9 kunjungan/Rp juta)",
    "Pertumbuhan pengunjung YoY: +44,1%  |  Total pengunjung 2024: ≈10,9 juta",
    "Total pendapatan 2024: ≈Rp339 miliar  |  Jam padat: 11:00–18:00",
    "4 persona (Premium 8% belanja ≈Rp1,02 jt/org)  |  Anggaran: semua Hemat (−3 s/d −4%)",
    "Dashboard: 4 halaman, 28 visual, 20 measure, 9 tabel model.",
]:
    b = c.add_paragraph(); b.paragraph_format.left_indent = Inches(0.1)
    rb = b.add_run("• " + line); rb.font.size = Pt(10)
doc.add_page_break()

# ===================== BAGIAN A: 2 CATATAN DOSEN =====================
section("BAGIAN A — Dua Catatan Dosen (paling sering ditanya)", NAVY)
qna("Prediksi dan integrasinya dengan data mining ada di mana saja?",
 ["Ada di 6 insight dengan 5 teknik data mining yang menyatu dalam satu alur keputusan:",
  "Forecasting Holt-Winters: I1.1 prediksi kunjungan (MAPE 7,3%) & I3.1 prediksi pendapatan (MAPE 14,5%).",
  "Clustering K-Means: I1.2 klaster jam padat & I2.2 segmentasi 4 persona.",
  "Estimation Regresi Linier: I2.1 efektivitas kanal promosi (R² 0,985).",
  "Variance Analysis: I3.2 selisih anggaran vs realisasi.",
  "Integrasi: hasil tiap teknik menjadi angka pada dasbor Power BI — bukan berhenti di notebook."],
 tip="'5 teknik, 6 insight, semua masuk dashboard'.")
qna("Apakah setiap dasbor/menu mendukung pengambilan keputusan yang jelas?",
 ["Ya. Tiap halaman = 1 pertanyaan bisnis → 1 insight → 1 keputusan:",
  "Overview → 'sehat/tidak?' → fokus perhatian manajemen.",
  "Kunjungan → 'kapan ramai?' → jadwal petugas & jam operasional.",
  "Pemasaran → 'kanal & segmen mana untung?' → realokasi anggaran promosi.",
  "Keuangan → 'pendapatan bulan depan & anggaran boros/hemat?' → target & kendali biaya."],
 tip="Pola 'satu halaman, satu pertanyaan, satu keputusan'.")
qna("Coba tunjukkan satu keputusan nyata yang lahir dari kombinasi dua dasbor.",
 ["Dari I3.2 diketahui anggaran hemat 3–4%; dari I2.1 diketahui Instagram paling efektif.",
  "Keputusan gabungan: alihkan sisa anggaran hemat ke kanal Instagram untuk menaikkan kunjungan — dasbor saling terhubung."])

# ===================== BAGIAN B: KONSEP BI & ADDIE =====================
section("BAGIAN B — Konsep BI, ADDIE & Latar Belakang")
qna("Apa definisi Business Intelligence?",
 ["Proses & teknologi mengubah data mentah menjadi informasi yang dapat ditindaklanjuti untuk pengambilan keputusan bisnis."])
qna("Apa masalah bisnis yang melatarbelakangi proyek ini?",
 ["Pengelola wisata Yogyakarta punya banyak data (kunjungan, tiket, promosi) tetapi belum terpakai untuk keputusan; belum ada alat pantau + prediktif terpadu."])
qna("Apa tujuan (objective) proyek secara spesifik?",
 ["Memantau kunjungan & pendapatan, memprediksi tren, dan mengukur efektivitas promosi agar keputusan operasional/keuangan/pemasaran lebih tepat."])
qna("Jelaskan 5 fase ADDIE dan penerapannya di sini.",
 ["Analysis: identifikasi kebutuhan & KPI.",
  "Design: rancang 4 halaman dasbor & metrik.",
  "Development: bangun pipeline data mining + Power BI.",
  "Implementation: dasbor berjalan dipakai pengguna.",
  "Evaluation: uji akurasi model (MAPE/R²) & kegunaan keputusan."])
qna("Kenapa ADDIE, bukan CRISP-DM atau SDLC?",
 ["ADDIE menekankan siklus rancang–kembangkan–evaluasi sebuah 'produk' (dasbor) dan mudah dipahami lintas anggota; tetap kompatibel dengan langkah data mining di dalam fase Development."])
qna("Apa perbedaan data, informasi, dan knowledge dalam konteks ini?",
 ["Data: angka kunjungan mentah. Informasi: 'Sabtu paling ramai'. Knowledge: 'tambah petugas Sabtu jam 11–18 agar layanan tetap baik'."])
qna("Siapa stakeholder / pengguna akhir dasbor?",
 ["Pengelola destinasi & Dinas Pariwisata sebagai pengambil keputusan operasional dan kebijakan."])
qna("Apa itu KPI dan sebutkan KPI utama proyek.",
 ["KPI = ukuran keberhasilan. Di sini: total pengunjung, pertumbuhan YoY, total pendapatan, profit, varians anggaran, kanal teratas."])
qna("Apa perbedaan BI deskriptif, prediktif, dan preskriptif? Proyek ini yang mana?",
 ["Deskriptif: apa yang terjadi (Overview). Prediktif: apa yang akan terjadi (forecast). Preskriptif: apa yang sebaiknya dilakukan (rekomendasi).",
  "Proyek mencakup ketiganya, dominan deskriptif + prediktif dengan rekomendasi keputusan."])
qna("Apa manfaat konkret proyek bagi pengelola?",
 ["Penjadwalan SDM sesuai jam padat, realokasi anggaran ke kanal efektif, antisipasi pendapatan, dan segmentasi pemasaran."])
qna("Apa ruang lingkup dan batasan proyek?",
 ["Lingkup: kunjungan, pendapatan, promosi destinasi Yogyakarta 2022–2024. Batasan: sebagian data sintetik terkalibrasi, belum real-time, belum ada variabel cuaca/event."])
qna("Bagaimana proyek ini menjawab pertanyaan bisnis 'kapan, siapa, berapa'?",
 ["Kapan → forecast & jam padat; Siapa → segmentasi persona; Berapa → pendapatan & anggaran."])

# ===================== BAGIAN C: DATA & METODOLOGI =====================
section("BAGIAN C — Data & Metodologi (titik rawan)", CORAL)
qna("Dari mana sumber data ini? Asli atau buatan?",
 ["Hibrida. Angka jangkar kunjungan Yogyakarta 2022–2024 RIIL dari publikasi resmi (BPS/Dinas).",
  "Data granular harian & per-pengunjung SINTETIK terkalibrasi: total bulanan dipaksa sama dengan angka riil, pola musiman mengikuti kenyataan."],
 tip="Jujur: anchor riil, granular sintetik terkalibrasi.")
qna("Kalau sebagian sintetik, apakah hasilnya valid?",
 ["Metode & pipeline 100% valid; begitu data mikro asli masuk, angka otomatis diperbarui tanpa ubah kode.",
  "Yang dibuktikan adalah KELAYAKAN sistem, bukan angka final untuk kebijakan resmi."])
qna("Kenapa memakai data sintetik, kenapa tidak cari yang asli?",
 ["Data mikro per-transaksi/per-pengunjung belum dibuka publik. Sintetik terkalibrasi adalah praktik lazim untuk prototipe BI dan uji kelayakan."])
qna("Bagaimana Anda memastikan data sintetik realistis?",
 ["Dikalibrasi ke total riil bulanan, mengikuti pola musiman (akhir pekan tinggi), dan rentang nilai (usia, belanja) diset rasional sesuai perilaku wisata."])
qna("Bagaimana proses ETL / persiapan data?",
 ["analisis.py membaca sumber → bentuk tabel fakta & dimensi (Dim_Tanggal, Fact_Bulanan, Fact_Kunjungan_Harian, dll) → ekspor CSV bersih UTF-8 untuk Power BI."])
qna("Berapa periode dan granularitas datanya?",
 ["Periode 2022–2024. Granularitas: bulanan (anchor), harian (kunjungan), dan per-pengunjung (segmentasi)."])
qna("Bagaimana menangani data hilang / outlier?",
 ["Konsistensi dijaga: penjumlahan harian harus sama dengan total bulanan; nilai ekstrem tak wajar disaring saat kalibrasi."])
qna("Apa itu skema bintang (star schema) dan kenapa dipakai?",
 ["Satu tabel fakta di tengah dikelilingi tabel dimensi (mis. Dim_Tanggal). Dipakai agar query cepat & relasi jelas di Power BI."])
qna("Apa variabel/fitur yang dipakai tiap model?",
 ["Forecast: deret waktu kunjungan/pendapatan. Regresi: biaya per kanal. Segmentasi: usia, pengeluaran, ukuran rombongan. Jam padat: jumlah/jam."])
qna("Bagaimana Anda menjamin reproducibility (hasil bisa diulang)?",
 ["Satu perintah (Bikin_PowerBI.bat) menjalankan analisis→CSV→dashboard; kode & data tersimpan, jadi hasil konsisten setiap dijalankan."])
qna("Apakah ada pembagian data latih/uji untuk evaluasi?",
 ["Untuk forecast, sebagian periode terakhir dijadikan uji untuk menghitung MAPE (membandingkan ramalan vs aktual)."])
qna("Apa etika/privasi data pengunjung dalam proyek ini?",
 ["Data per-pengunjung sintetik/agregat, tidak memuat identitas pribadi; segmentasi hanya memakai atribut demografis umum."])

# ===================== BAGIAN D: DATA MINING PER INSIGHT =====================
section("BAGIAN D — Metode Data Mining per Insight")
qna("[I1.1] Kenapa Holt-Winters untuk prediksi kunjungan?",
 ["Kunjungan punya musiman mingguan kuat; Holt-Winters menangkap level+tren+musiman (seasonal=7) sekaligus.",
  "Hasil MAPE 7,3% (akurat). Puncak Sabtu ≈61 ribu, rata-rata ≈45 ribu/hari."],
 tip="MAPE <10% = highly accurate.")
qna("[I1.1] Apa arti MAPE 7,3% dalam bahasa awam?",
 ["Rata-rata meleset 7,3% dari nilai sebenarnya; jika ramalan 45.000, meleset ±–3.300. Cukup akurat untuk perencanaan operasional."])
qna("[I1.1] Bagaimana ramalan ini dipakai mengambil keputusan?",
 ["Menjadwalkan kapasitas & petugas ekstra menjelang akhir pekan, dan menyiapkan logistik saat puncak Sabtu."])
qna("[I1.2] Kenapa K-Means untuk jam padat, bukan rata-rata biasa?",
 ["K-Means mengelompokkan jam ke 'padat/sedang/sepi' secara objektif dari data, bukan ambang manual subjektif.",
  "Jam padat 11:00–18:00, rata-rata 2.164/jam vs 845 saat sepi."])
qna("[I1.2] Apa keputusan dari klaster jam padat?",
 ["Tambah petugas & atur shift pada jam 11–18, prioritas akhir pekan; jam sepi untuk perawatan/maintenance."])
qna("[I2.1] Bagaimana regresi mengukur efektivitas promosi?",
 ["Estimasi kunjungan sebagai fungsi biaya tiap kanal. Koefisien = tambahan kunjungan per Rp1 juta belanja.",
  "Instagram 402,9 > TikTok 353,8 > Website 256,1 > Travel Fair 194,0."])
qna("[I2.1] Apa arti R² = 0,985?",
 ["98,5% variasi kunjungan dapat dijelaskan oleh biaya kanal — model sangat pas dengan data."])
qna("[I2.1] R² setinggi itu, apakah overfitting?",
 ["Mungkin karena data terkalibrasi & kanal terbatas. Kami tekankan arah & peringkat kanal, bukan angka mutlak; validasi lanjut perlu data riil lebih banyak."],
 tip="Akui risiko overfitting; fokus ke peringkat kanal.")
qna("[I2.1] Keputusan apa dari regresi kanal?",
 ["Geser anggaran ke Instagram/TikTok; evaluasi Travel Fair karena ROI terendah."])
qna("[I2.2] Dasar segmentasi 4 persona apa?",
 ["K-Means atas usia, pengeluaran, ukuran rombongan → 4 persona bermakna bisnis dan bisa ditindaklanjuti."])
qna("[I2.2] Sebutkan 4 persona dan implikasinya.",
 ["Anak Muda/Backpacker 33% (usia 22, belanja ≈331rb).",
  "Keluarga/Rombongan 32% (usia 26, rombongan 4,9).",
  "Wisatawan Reguler 28% (usia 44).",
  "Premium 8% tapi belanja ≈Rp1,02 jt/org (≈3x) → target pendapatan tinggi."])
qna("[I2.2] Kenapa 4 klaster, bukan 3 atau 5?",
 ["Ditentukan dari evaluasi (elbow/inertia) + kebermaknaan bisnis; 4 memberi persona berbeda yang tiap-tiap bisa ditindaklanjuti."])
qna("[I3.1] Kenapa MAPE pendapatan 14,5% lebih tinggi dari kunjungan?",
 ["Pendapatan = kunjungan × harga tiket × bauran segmen — menumpuk lebih banyak sumber variasi.",
  "14,5% masih dalam rentang 'good forecast' (10–20%) untuk data bisnis bulanan."],
 tip="Akui lebih tinggi, jelaskan sebab berlapis, tegaskan masih layak.")
qna("[I3.1] Berapa proyeksi pendapatan dan gunanya?",
 ["Jan 2025 ≈Rp32,5 miliar lalu menurun mengikuti musim. Dipakai menetapkan target realistis & antisipasi arus kas."])
qna("[I3.2] Apa temuan variance analysis anggaran?",
 ["Semua kategori Hemat: Operasional −3,9%, Promosi −4,0%, Perawatan −3,3% (realisasi < anggaran)."])
qna("[I3.2] Apakah 'hemat' selalu baik?",
 ["Belum tentu — bisa berarti program promosi kurang dijalankan. Karena itu dikaitkan dengan I2.1 agar dana dialihkan ke kanal efektif, bukan sekadar disimpan."],
 tip="Jawaban dewasa: hemat belum tentu bagus.")
qna("Apa beda forecasting dan estimation di proyek ini?",
 ["Forecasting: proyeksi nilai masa depan dari deret waktu (I1.1, I3.1).",
  "Estimation: menaksir hubungan/nilai dari variabel lain pada periode sama (I2.1, I3.2)."])
qna("Apa itu supervised vs unsupervised, dan model mana masuk mana?",
 ["Supervised (ada target): regresi I2.1. Unsupervised (tanpa label): clustering I1.2 & I2.2. Forecast time-series di antaranya (pola dari histori)."])
qna("Apa itu K-Means secara singkat?",
 ["Algoritma mengelompokkan data ke K klaster dengan meminimalkan jarak titik ke pusat klaster (centroid)."])
qna("Kenapa tidak pakai ARIMA/LSTM/Prophet?",
 ["Data bulanan/mingguan dengan musiman jelas & sampel terbatas: Holt-Winters cukup akurat (7,3%), ringan, mudah dijelaskan.",
  "LSTM butuh data jauh lebih banyak & kurang interpretatif — trade-off tak sepadan."],
 tip="'Model paling sederhana yang cukup akurat'.")
qna("Bagaimana Anda mengevaluasi kualitas tiap model?",
 ["Forecast: MAPE. Regresi: R². Clustering: kebermaknaan bisnis + inertia/elbow. Variance: selisih % anggaran."])
qna("Apakah korelasi = kausalitas dalam regresi kanal?",
 ["Tidak. Regresi menunjukkan asosiasi, bukan sebab-akibat mutlak; keputusan promosi tetap perlu uji A/B untuk konfirmasi."],
 tip="Bedakan korelasi vs kausalitas — poin plus.")
qna("Apa asumsi yang mendasari model regresi linier Anda?",
 ["Hubungan linier biaya–kunjungan, error acak, tak ada multikolinearitas ekstrem; disadari sebagai penyederhanaan."])

# ===================== BAGIAN E: DASHBOARD & POWER BI =====================
section("BAGIAN E — Dashboard & Power BI (teknis)")
qna("Kenapa memilih Power BI?",
 ["Interaktif, mudah dibagikan, mendukung refresh data, dan integrasi dengan hasil Python — cocok untuk pengguna non-teknis."])
qna("Jelaskan struktur dasbor Anda.",
 ["4 halaman: Overview, Kunjungan, Pemasaran, Keuangan. Total 28 visual, 20 measure, 9 tabel model (skema bintang)."])
qna("Bagaimana hasil Python masuk ke Power BI?",
 ["analisis.py menjalankan data mining → ekspor CSV/tabel → dimuat ke model → measure DAX hitung KPI → visual tampilkan."])
qna("Apa itu measure dan beri contoh.",
 ["Perhitungan dinamis DAX yang menyesuaikan filter. Contoh: Total Pengunjung, Total Pendapatan, Total Profit, Varians Anggaran %, Kanal Teratas."])
qna("Apa beda measure dan calculated column?",
 ["Measure dihitung saat query (dinamis, hemat memori); calculated column dihitung & disimpan per baris saat muat data."])
qna("Apa itu DAX?",
 ["Data Analysis Expressions — bahasa formula Power BI untuk measure & kolom, mis. SUM, CALCULATE, TOPN, CONCATENATEX."])
qna("Bagaimana measure 'Kanal Teratas' dibuat?",
 ["Memakai TOPN untuk ambil kanal dengan nilai tertinggi lalu CONCATENATEX untuk menampilkan namanya sebagai teks."])
qna("Apa visual yang dipakai di halaman Kunjungan dan kenapa?",
 ["Tren garis untuk forecast, dan matrix heatmap Jam×Hari untuk kepadatan — gradasi warna langsung menunjukkan jam & hari padat."])
qna("Apa visual di halaman Pemasaran?",
 ["Bar peringkat efektivitas kanal (I2.1) dan scatter/bubble segmen persona (I2.2, ukuran = jumlah orang)."])
qna("Apa visual di halaman Keuangan?",
 ["Tren pendapatan + forecast, dan gauge realisasi vs anggaran (Y=biaya, target=anggaran)."])
qna("Apa itu slicer/filter dan manfaatnya?",
 ["Kontrol untuk menyaring data (mis. per tahun/kanal); memungkinkan pengguna menggali keputusan sendiri secara interaktif."])
qna("Bagaimana data di-refresh saat ada data baru?",
 ["Ganti/isi ulang CSV sumber lalu Refresh di Power BI; measure & visual otomatis mengikuti."])
qna("Bagaimana menjaga dasbor tetap 'mendukung keputusan', bukan sekadar cantik?",
 ["Setiap visual diberi judul berupa pertanyaan bisnis & disertai insight/rekomendasi, bukan grafik tanpa konteks."])
qna("Apa tantangan teknis terbesar membangun dasbor & bagaimana diatasi?",
 ["Menyatukan hasil 5 model ke satu model data konsisten; diatasi dengan skema bintang + pipeline satu-klik yang reproducible."])

# ===================== BAGIAN F: INTERPRETASI & KEPUTUSAN =====================
section("BAGIAN F — Interpretasi & Pengambilan Keputusan")
qna("Dari semua temuan, apa 3 rekomendasi utama Anda?",
 ["Jadwalkan petugas pada jam 11–18 & akhir pekan (I1.1/I1.2).",
  "Prioritaskan anggaran promosi ke Instagram; evaluasi Travel Fair (I2.1).",
  "Garap segmen Premium & sesuaikan paket per persona (I2.2)."])
qna("Bagaimana proyek ini meningkatkan pendapatan?",
 ["Dengan mengarahkan promosi ke kanal ber-ROI tinggi dan menargetkan segmen Premium, serta memastikan kapasitas cukup saat puncak agar tak kehilangan pengunjung."])
qna("Bagaimana proyek ini menghemat/menertibkan biaya?",
 ["Variance analysis mengungkap kategori boros/hemat; penjadwalan berbasis jam padat menghindari over-staffing saat sepi."])
qna("Insight mana yang paling berdampak menurut Anda?",
 ["Regresi kanal (I2.1) — langsung mengarahkan alokasi anggaran promosi, pengungkit pertumbuhan tercepat."])
qna("Bagaimana mengukur keberhasilan setelah rekomendasi diterapkan?",
 ["Pantau perubahan kunjungan per kanal, rasio biaya-per-kunjungan, dan pendapatan segmen Premium sebelum vs sesudah."])
qna("Apa risiko bisnis yang bisa dibaca dari dasbor?",
 ["Ketergantungan pada musim (fluktuasi tajam) dan pada segmen non-Premium yang belanja rendah; perlu diversifikasi & strategi upsell."])
qna("Bagaimana Anda memprioritaskan rekomendasi bila anggaran terbatas?",
 ["Dahulukan yang ber-ROI jelas & murah dijalankan: realokasi ke Instagram dan penjadwalan SDM (tak butuh belanja baru)."])
qna("Bagaimana insight ini bisa salah menyesatkan keputusan?",
 ["Jika data sumber bias/tak lengkap atau prediksi meleset; karena itu prediksi jadi pendukung, bukan pengganti pertimbangan manusia."])

# ===================== BAGIAN G: KRITIS & MENJEBAK =====================
section("BAGIAN G — Pertanyaan Kritis & Menjebak", CORAL)
qna("Apa kelemahan/keterbatasan proyek ini?",
 ["Sebagian data sintetik; belum real-time; model belum retrain otomatis; belum ada variabel cuaca/event."],
 tip="Menyebut keterbatasan sendiri = nilai plus.")
qna("Kalau prediksi meleset jauh, apa dampak & mitigasinya?",
 ["Dampak: salah staffing / salah target. Mitigasi: gunakan rentang (interval), pantau MAPE tiap periode, jadikan pendukung keputusan."])
qna("Bukankah data sintetik membuat hasil 'terlalu bagus'?",
 ["Mungkin, karena itu kami tekankan metode & arah temuan, bukan angka mutlak; validasi akhir menunggu data riil."])
qna("Apa bedanya proyek ini dengan sekadar membuat grafik di Excel?",
 ["Ada lapisan prediktif (forecast), segmentasi, & estimasi kausal, plus interaktivitas dan orientasi keputusan — bukan pelaporan statis."])
qna("Kenapa yakin Instagram terbaik, bukan kebetulan data?",
 ["Peringkat konsisten dengan R² tinggi & pola belanja; tetapi kami rekomendasikan uji A/B untuk konfirmasi sebelum realokasi besar."])
qna("Apakah 4 persona ini stabil bila data berubah?",
 ["Klaster bisa bergeser; karena itu segmentasi perlu diperbarui berkala (re-clustering) saat data baru masuk."])
qna("Kalau saya bilang MAPE 14,5% terlalu besar, bagaimana?",
 ["Untuk peramalan pendapatan bulanan bisnis, 10–20% tergolong baik; kami transparan soal sebab (efek berlapis) & terus perbaiki dengan variabel tambahan."])
qna("Kenapa tidak menambah variabel cuaca/event sekarang?",
 ["Keterbatasan data pada tahap prototipe; arsitektur sudah disiapkan agar variabel itu mudah ditambah di iterasi berikutnya."])
qna("Bagaimana Anda menghindari bias dalam segmentasi?",
 ["Memakai atribut objektif (usia, belanja, rombongan), menstandarkan skala fitur, dan mengevaluasi hasil secara bisnis, bukan asumsi awal."])
qna("Apa satu hal yang akan Anda perbaiki bila punya waktu lagi?",
 ["Integrasi data tiket real-time + retrain terjadwal & alert otomatis agar dasbor benar-benar operasional harian."])
qna("Bagaimana memastikan angka di dasbor benar (validasi)?",
 ["Cek silang total dasbor dengan angka anchor riil; rekonsiliasi harian–bulanan harus cocok."])
qna("Apakah menambah klaster/model membuat lebih akurat?",
 ["Tidak selalu — bisa overfit & sulit ditindaklanjuti; kami pilih kompleksitas seperlunya (parsimony)."])
qna("Kalau stakeholder tak percaya prediksi, bagaimana meyakinkan?",
 ["Tunjukkan MAPE pada data uji (ramalan vs aktual) dan mulai dari keputusan berisiko rendah untuk membangun kepercayaan."])
qna("Apa asumsi terbesar yang bila salah meruntuhkan kesimpulan?",
 ["Bahwa data sintetik mewakili perilaku nyata; bila pola riil berbeda, angka berubah — tapi kerangka keputusan tetap berlaku."])

# ===================== BAGIAN H: STATISTIK & TEKNIS LANJUT =====================
section("BAGIAN H — Statistik & Teknis Lanjut")
qna("Bagaimana cara menghitung MAPE?",
 ["Rata-rata dari |aktual − ramalan| / |aktual| × 100% pada periode uji."])
qna("Apa itu overfitting dan underfitting?",
 ["Overfitting: model hafal data latih, buruk di data baru. Underfitting: model terlalu sederhana, gagal menangkap pola."])
qna("Apa itu seasonality, trend, dan residual?",
 ["Seasonality: pola berulang (mingguan/tahunan). Trend: arah jangka panjang. Residual: sisa acak setelah keduanya dijelaskan."])
qna("Bagaimana memilih parameter seasonal (7 vs 12)?",
 ["7 untuk pola mingguan (data harian kunjungan), 12 untuk pola tahunan (data bulanan pendapatan)."])
qna("Apa itu centroid dan inertia dalam K-Means?",
 ["Centroid: pusat klaster. Inertia: total jarak kuadrat titik ke centroid-nya; dipakai menilai kekompakan klaster (elbow)."])
qna("Kenapa perlu standarisasi/normalisasi fitur sebelum clustering?",
 ["Agar variabel berskala besar (mis. pengeluaran) tak mendominasi jarak; semua fitur diperlakukan setara."])
qna("Apa itu p-value / signifikansi dalam regresi?",
 ["Ukuran apakah pengaruh sebuah variabel kemungkinan bukan kebetulan; makin kecil, makin meyakinkan."])
qna("Apa itu confidence/prediction interval pada forecast?",
 ["Rentang di sekitar ramalan yang kemungkinan besar memuat nilai sebenarnya; menyampaikan ketidakpastian, bukan satu angka pasti."])

# ===================== BAGIAN I: PRESENTASI & KELOMPOK =====================
section("BAGIAN I — Presentasi, Kontribusi & Penutup", GOLD)
qna("Apa kontribusi masing-masing anggota kelompok?",
 ["(Isi sesuai pembagian tim) mis.: data & ETL, pemodelan data mining, pembuatan dashboard, penyusunan dokumen ADDIE & presentasi.",
  "Tekankan setiap anggota memahami keseluruhan alur, bukan hanya bagiannya."],
 tip="Sepakati pembagian ini sebelum sidang agar jawaban seragam.")
qna("Apa yang paling Anda pelajari dari proyek ini?",
 ["Bahwa nilai BI bukan pada model tercanggih, melainkan pada keputusan yang dihasilkan — kesederhanaan yang tepat & orientasi aksi."])
qna("Kalau proyek dilanjutkan jadi produk nyata, langkah berikutnya?",
 ["Sambungkan sumber data tiket real-time, deploy ke Power BI Service, tambah alert & retrain terjadwal, uji A/B rekomendasi promosi."])
qna("Apa satu kalimat kesimpulan proyek Anda?",
 ["Dengan menggabungkan 5 teknik data mining ke dalam 4 dasbor Power BI, pengelola wisata Yogyakarta dapat memantau, memprediksi, dan MEMUTUSKAN berbasis data — bukan intuisi."])
qna("Jika hanya satu dasbor yang boleh dipakai, pilih yang mana & kenapa?",
 ["Pemasaran — karena mengubah alokasi anggaran promosi memberi dampak pendapatan tercepat & terukur (I2.1)."])
qna("Bagaimana Anda memastikan presentasi ini mendukung keputusan, bukan sekadar laporan?",
 ["Tiap slide/dasbor ditutup dengan rekomendasi aksi ('keputusannya adalah…'), sesuai catatan dosen."])

# ===================== CHECKLIST =====================
section("CHECKLIST TERAKHIR SEBELUM MAJU", GOLD)
for line in [
    "Hafal alur 1 kalimat: Data hibrida → 5 teknik data mining → 6 insight → 4 dasbor → keputusan.",
    "Hafal 4 angka: MAPE 7,3% | R² 0,985 | +44,1% YoY | MAPE 14,5%.",
    "Siapkan jawaban jujur soal data sintetik terkalibrasi & MAPE 14,5%.",
    "Untuk tiap dasbor latih kalimat: '…sehingga keputusannya adalah ___'.",
    "Sepakati pembagian kontribusi anggota sebelum masuk ruang sidang.",
    "Buka dashboard di laptop sebelum mulai; jangan bergantung koneksi internet.",
]:
    b = doc.add_paragraph(); b.paragraph_format.left_indent = Inches(0.2)
    rb = b.add_run("✓ " + line); rb.font.size = Pt(10.5); rb.font.color.rgb = NAVY

# footer info total
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10)
r = p.add_run(f"Total pertanyaan dalam dokumen: {N[0]}")
r.font.italic = True; r.font.size = Pt(9); r.font.color.rgb = GREY

doc.save(OUT)
print("SAVED:", OUT, "| total Q =", N[0])
