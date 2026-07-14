# -*- coding: utf-8 -*-
"""
Membangun dokumen antisipasi pertanyaan penguji + materi jawaban
untuk sidang/presentasi proyek BI Pariwisata Yogyakarta (Kelompok 1).
Output: Antisipasi_Pertanyaan_Penguji_Kelompok1.docx  (di root proyek)
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Antisipasi_Pertanyaan_Penguji_Kelompok1.docx")

NAVY  = RGBColor(0x1B, 0x2A, 0x4A)
TEAL  = RGBColor(0x0F, 0x76, 0x6E)
GOLD  = RGBColor(0xB8, 0x86, 0x0B)
CORAL = RGBColor(0xC0, 0x39, 0x2B)
GREY  = RGBColor(0x55, 0x55, 0x55)

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)

def h_title(text, sub=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = NAVY
    if sub:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(sub)
        r2.font.size = Pt(12); r2.font.color.rgb = GREY

def section(num, text, color=TEAL):
    p = doc.add_paragraph()
    p.space_before = Pt(14)
    r = p.add_run(f"{num}  {text}")
    r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = color
    # garis bawah tipis
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2"); bottom.set(qn("w:color"), "0F766E")
    pbdr.append(bottom); pPr.append(pbdr)

def qna(q, a_lines, tip=None):
    # Pertanyaan
    pq = doc.add_paragraph()
    pq.space_before = Pt(8)
    rq = pq.add_run("T: ")
    rq.font.bold = True; rq.font.color.rgb = CORAL; rq.font.size = Pt(11)
    rq2 = pq.add_run(q)
    rq2.font.bold = True; rq2.font.color.rgb = NAVY; rq2.font.size = Pt(11)
    # Jawaban
    pa = doc.add_paragraph()
    ra = pa.add_run("J: ")
    ra.font.bold = True; ra.font.color.rgb = TEAL
    first = True
    for line in a_lines:
        if first:
            pa.add_run(line); first = False
        else:
            b = doc.add_paragraph(style=None)
            b.paragraph_format.left_indent = Inches(0.3)
            rb = b.add_run("•  " + line)
            rb.font.size = Pt(10.5)
    if tip:
        pt = doc.add_paragraph()
        pt.paragraph_format.left_indent = Inches(0.3)
        rt = pt.add_run("Kunci jawab: " + tip)
        rt.font.italic = True; rt.font.size = Pt(9.5); rt.font.color.rgb = GOLD

# ============================ HALAMAN SAMPUL ============================
for _ in range(3): doc.add_paragraph()
h_title("ANTISIPASI PERTANYAAN PENGUJI",
        "Panduan Tanya-Jawab & Materi Presentasi")
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Proyek Business Intelligence (Metode ADDIE)")
r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = TEAL
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('"BI untuk Pemantauan Kunjungan, Pendapatan & Efektivitas\nPromosi Destinasi Wisata Yogyakarta"')
r.font.size = Pt(12); r.font.color.rgb = GREY
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Kelompok 1 — Informatika UII\nDosen: Kholid Haryono")
r.font.size = Pt(11); r.font.color.rgb = NAVY

# kotak strategi
doc.add_paragraph()
tbl = doc.add_table(rows=1, cols=1); tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
c = tbl.rows[0].cells[0]; shade(c, "F3F6FB")
c.width = Inches(6)
pp = c.paragraphs[0]
rr = pp.add_run("STRATEGI MENJAWAB (baca dulu sebelum sidang)")
rr.font.bold = True; rr.font.color.rgb = NAVY; rr.font.size = Pt(11)
for line in [
    "1. Jawab singkat–padat dulu, baru elaborasi bila diminta. Jangan berceramah.",
    "2. Selalu tutup jawaban teknis dengan 'sehingga keputusan yang diambil adalah…' "
    "— dosen menekankan setiap dasbor HARUS mendukung keputusan.",
    "3. Bila ditanya hal yang tidak tahu: akui, lalu tawarkan pendekatan. "
    "Jangan mengarang angka.",
    "4. Kuasai 2 titik rawan: (a) data sebagian sintetik, (b) MAPE pendapatan 14,5%.",
    "5. Hafal alur: Data → 5 metode data mining → Insight → Dashboard → Keputusan.",
]:
    b = c.add_paragraph(); b.paragraph_format.left_indent = Inches(0.1)
    rb = b.add_run(line); rb.font.size = Pt(10)

doc.add_page_break()

# ============================ 0. RINGKASAN JAWABAN 2 CATATAN DOSEN ============================
section("0", "Dua Catatan Dosen — Jawaban Wajib Hafal", NAVY)
doc.add_paragraph(
    "Dua pertanyaan ini hampir pasti diulang. Siapkan jawaban baku berikut.")

qna("Prediksi dan integrasinya dengan data mining ada di mana saja?",
    ["Ada di 6 insight, memakai 5 teknik data mining yang saling terintegrasi dalam satu alur keputusan:",
     "Forecasting (Holt-Winters): I1.1 prediksi kunjungan harian (MAPE 7,3%) dan I3.1 prediksi pendapatan bulanan (MAPE 14,5%).",
     "Clustering (K-Means): I1.2 klaster jam padat (operasional) dan I2.2 segmentasi 4 persona pengunjung (pemasaran).",
     "Estimation (Regresi Linier): I2.1 estimasi efektivitas tiap kanal promosi (R² 0,985).",
     "Variance Analysis: I3.2 estimasi selisih anggaran vs realisasi.",
     "Integrasinya: hasil tiap teknik langsung menjadi angka pada dasbor Power BI, bukan berhenti di notebook — jadi prediksi TERINTEGRASI ke alat pemantauan harian."],
    tip="Sebut '5 teknik, 6 insight, semua masuk ke dashboard' — itu inti jawabannya.")

qna("Apakah setiap dasbor/menu mendukung pengambilan keputusan yang jelas?",
    ["Ya. Setiap halaman dirancang menjawab satu pertanyaan bisnis dan berujung pada satu aksi:",
     "Overview → 'sehat/tidak bisnisnya?' → keputusan alokasi perhatian manajemen.",
     "Kunjungan → 'kapan ramai?' → keputusan jadwal petugas & jam operasional.",
     "Pemasaran → 'kanal & segmen mana yang untung?' → keputusan realokasi anggaran promosi.",
     "Keuangan → 'pendapatan bulan depan & anggaran boros/hemat?' → keputusan target & kendali biaya.",
     "Jadi tiap menu = 1 pertanyaan → 1 insight → 1 keputusan."],
    tip="Pola 'satu halaman, satu pertanyaan, satu keputusan' adalah senjata utama.")

doc.add_page_break()

# ============================ 1. UMUM & KONSEP ============================
section("1", "Konsep BI, ADDIE & Latar Belakang")
qna("Apa itu Business Intelligence dan mengapa relevan untuk kasus ini?",
    ["BI adalah proses mengubah data mentah menjadi informasi yang dapat ditindaklanjuti untuk pengambilan keputusan.",
     "Relevan karena pengelola wisata Yogyakarta punya banyak data (kunjungan, tiket, promosi) tapi belum terpakai untuk keputusan; BI menyatukannya jadi dasbor pemantau + prediktif."])
qna("Kenapa memakai metode ADDIE, bukan yang lain?",
    ["ADDIE (Analysis, Design, Development, Implementation, Evaluation) cocok karena proyek ini membangun 'produk' dasbor secara bertahap dan iteratif.",
     "Analysis = kebutuhan & KPI; Design = rancangan dasbor; Development = pipeline data mining + Power BI; Implementation = dasbor jalan; Evaluation = uji akurasi model (MAPE) & kegunaan keputusan."])
qna("Siapa pengguna akhir dasbor ini dan apa manfaat konkretnya?",
    ["Pengelola destinasi / Dinas Pariwisata sebagai pengambil keputusan.",
     "Manfaat: menjadwalkan SDM sesuai jam padat, mengalihkan anggaran ke kanal promosi paling efektif, dan mengantisipasi pendapatan sebelum kejadian."])

# ============================ 2. DATA (TITIK RAWAN) ============================
section("2", "Data & Metodologi (Titik Rawan — Kuasai!)", CORAL)
qna("Dari mana data ini? Apakah data asli?",
    ["Bersifat HIBRIDA. Angka jangkar (anchor) kunjungan Yogyakarta 2022–2024 memakai data RIIL dari publikasi resmi (BPS/Dinas).",
     "Data granular harian & per-pengunjung bersifat SINTETIK yang DIKALIBRASI: total bulanannya dipaksa sama persis dengan angka riil, sebarannya mengikuti pola musiman nyata (akhir pekan tinggi, dst).",
     "Ini praktik lazim untuk prototipe BI ketika data mikro belum dibuka publik."],
    tip="Jangan mengklaim semua asli. Jujur: anchor riil, granular sintetik terkalibrasi. Ini justru menunjukkan kematangan metodologi.")
qna("Kalau datanya sebagian sintetik, apakah hasil prediksinya valid?",
    ["Metode & pipeline-nya 100% valid dan siap pakai — begitu data mikro asli dimasukkan, angka akan otomatis diperbarui tanpa ubah kode.",
     "Karena sintetik dikalibrasi ke total riil dan pola musiman riil, hasilnya realistis untuk demonstrasi pengambilan keputusan.",
     "Yang kami buktikan adalah KELAYAKAN sistem, bukan angka final untuk kebijakan resmi."])
qna("Bagaimana proses pembersihan/persiapan data (ETL)?",
    ["Skrip analisis.py membaca sumber, menyusun tabel fakta & dimensi (Dim_Tanggal, Fact_Bulanan, Fact_Kunjungan_Harian, dll), lalu mengekspor CSV bersih (UTF-8) untuk Power BI.",
     "Konsistensi dijaga: total harian dijumlahkan ulang harus sama dengan total bulanan anchor."])

# ============================ 3. DATA MINING PER INSIGHT ============================
section("3", "Metode Data Mining per Insight")

qna("[I1.1] Kenapa memilih Holt-Winters untuk prediksi kunjungan?",
    ["Kunjungan wisata punya pola MUSIMAN mingguan kuat (akhir pekan melonjak). Holt-Winters menangkap level + tren + musiman (seasonal=7 hari) sekaligus.",
     "Hasil: MAPE 7,3% (error rata-rata <8%, tergolong akurat). Ramalan 7 hari: puncak Sabtu ±61 ribu, rata-rata ±45 ribu/hari.",
     "Keputusan: siapkan kapasitas & petugas ekstra menjelang akhir pekan."],
    tip="MAPE 7,3% = sangat baik. Bandingkan: <10% biasanya dianggap 'highly accurate'.")
qna("[I1.2] Kenapa K-Means untuk jam padat, bukan sekadar rata-rata?",
    ["K-Means mengelompokkan jam ke klaster 'padat/sedang/sepi' secara objektif dari data, bukan ambang manual yang subjektif.",
     "Hasil: jam padat 11:00–18:00 (rata-rata 2.164 pengunjung/jam vs 845 saat sepi).",
     "Keputusan: tambah petugas & atur shift pada jam 11–18, prioritas akhir pekan."])
qna("[I2.1] Regresi linier untuk efektivitas promosi — bagaimana interpretasinya?",
    ["Model: estimasi kunjungan sebagai fungsi biaya tiap kanal. R² = 0,985 (98,5% variasi terjelaskan).",
     "Koefisien per Rp1 juta: Instagram 402,9 > TikTok 353,8 > Website 256,1 > Travel Fair 194,0 kunjungan.",
     "Keputusan: geser anggaran ke Instagram/TikTok; evaluasi Travel Fair karena ROI terendah."],
    tip="Koefisien = tambahan kunjungan per Rp1 juta belanja. Instagram paling 'murah per kunjungan'.")
qna("[I2.2] Segmentasi 4 persona — apa dasar dan gunanya?",
    ["K-Means atas usia, pengeluaran, ukuran rombongan menghasilkan 4 persona: Anak Muda/Backpacker (33%), Keluarga (32%), Reguler (28%), Premium (8%).",
     "Premium hanya 8% populasi tapi belanja ±Rp1,02 juta/orang (≈3x lainnya).",
     "Keputusan: paket khusus & kanal berbeda per persona; garap segmen Premium untuk pendapatan."])
qna("[I3.1] Kenapa MAPE pendapatan 14,5% lebih tinggi dari kunjungan?",
    ["Pendapatan = kunjungan × harga tiket × bauran segmen, jadi menumpuk lebih banyak sumber variasi (volatilitas lebih tinggi).",
     "14,5% masih dalam rentang 'good forecast' (10–20%) untuk data bisnis bulanan.",
     "Proyeksi: Jan 2025 ±Rp32,5 miliar, lalu menurun mengikuti musim.",
     "Keputusan: tetapkan target realistis & antisipasi arus kas."],
    tip="Jangan defensif. Akui lebih tinggi, jelaskan SEBABNYA (efek berlapis), tegaskan masih layak.")
qna("[I3.2] Variance analysis anggaran — apa temuannya?",
    ["Semua kategori berstatus 'Hemat': Operasional -3,9%, Promosi -4,0%, Perawatan -3,3% (realisasi < anggaran).",
     "Keputusan: dana hemat bisa direalokasi ke kanal promosi paling efektif (lihat I2.1) — antar-dasbor saling terhubung."])

# ============================ 4. DASHBOARD & POWER BI ============================
section("4", "Dashboard, Power BI & Teknis")
qna("Kenapa Power BI, dan bagaimana strukturnya?",
    ["Power BI dipilih karena interaktif, mudah dibagikan, dan mendukung refresh data.",
     "Struktur 4 halaman: Overview, Kunjungan, Pemasaran, Keuangan — total 28 visual, 20 measure, 9 tabel model (skema bintang: fakta + dimensi tanggal)."])
qna("Bagaimana hasil model (Python) bisa masuk ke Power BI?",
    ["Pipeline: analisis.py menjalankan data mining → hasil diekspor sebagai CSV/tabel → dimuat ke model Power BI → measure DAX menghitung KPI → visual menampilkan.",
     "Satu perintah (Bikin_PowerBI.bat) menjalankan seluruh rantai analisis→dashboard, jadi reproducible."])
qna("Apa itu 'measure' dan beri contoh yang dipakai.",
    ["Measure = perhitungan dinamis DAX yang menyesuaikan filter. Contoh: Total Pengunjung, Total Pendapatan, Total Profit, Varians Anggaran %, Kanal Teratas (TOPN/CONCATENATEX).",
     "Karena dinamis, satu measure melayani banyak konteks (per bulan, per kanal) tanpa hitung ulang manual."])
qna("Bagaimana dasbor menunjukkan kesehatan bisnis di Overview?",
    ["6 KPI utama: Total Pengunjung 2024 ±10,9 juta (tumbuh +44,1% YoY), Total Pendapatan ±Rp339 miliar, Profit, Status Anggaran (hemat), dan Kanal Teratas (Instagram).",
     "Manajemen cukup lihat satu layar untuk tahu perlu tindakan atau tidak."])

# ============================ 5. PERTANYAAN KRITIS / MENJEBAK ============================
section("5", "Pertanyaan Kritis & Menjebak", CORAL)
qna("Apa keterbatasan proyek ini dan rencana pengembangannya?",
    ["Keterbatasan: sebagian data sintetik; model belum otomatis retrain; belum ada data cuaca/event sebagai variabel prediktor.",
     "Pengembangan: integrasi data tiket real-time, tambah variabel eksternal (cuaca, hari libur, event), retrain terjadwal, dan alert otomatis."],
    tip="Menyebut keterbatasan sendiri = nilai plus. Menunjukkan Anda paham batas validitas.")
qna("Kalau prediksi meleset, apa dampaknya dan bagaimana mitigasinya?",
    ["Dampak: over/under-staffing atau target keuangan salah.",
     "Mitigasi: pakai rentang (interval), pantau MAPE tiap periode, dan perlakukan prediksi sebagai pendukung — bukan pengganti — keputusan manusia."])
qna("Kenapa tidak pakai model yang lebih canggih (ARIMA/LSTM/Prophet)?",
    ["Untuk data bulanan/mingguan dengan musiman jelas dan sampel terbatas, Holt-Winters cukup akurat (MAPE 7,3%), ringan, dan mudah dijelaskan ke pemangku kepentingan.",
     "Model kompleks (LSTM) butuh data jauh lebih banyak dan mengurangi interpretabilitas — trade-off tidak sepadan pada tahap ini."],
    tip="'Model paling sederhana yang cukup akurat' = jawaban dewasa. Hindari canggih demi canggih.")
qna("Apa perbedaan prediksi (forecasting) dan estimasi (estimation) di proyek ini?",
    ["Forecasting = memproyeksikan nilai MASA DEPAN dari deret waktu (I1.1 kunjungan, I3.1 pendapatan).",
     "Estimation = menaksir hubungan/nilai dari variabel lain pada periode yang sama (I2.1 regresi kanal, I3.2 variance).",
     "Keduanya bagian dari 'predictive analytics' dalam data mining."])
qna("Bagaimana Anda tahu K-Means memilih jumlah klaster yang tepat?",
    ["Jumlah klaster ditentukan dari kebutuhan bisnis + evaluasi (mis. elbow/inertia): 3 tingkat kepadatan jam dan 4 persona yang secara bisnis bermakna dan bisa ditindaklanjuti.",
     "Klaster yang tidak bisa ditindaklanjuti tidak berguna, jadi kami utamakan interpretabilitas."])

# ============================ PENUTUP ============================
section("6", "Checklist Sebelum Maju", GOLD)
for line in [
    "Hafal alur 1 kalimat: Data hibrida → 5 teknik data mining → 6 insight → 4 dasbor → keputusan.",
    "Hafal 4 angka kunci: MAPE 7,3% (kunjungan), R² 0,985 (promosi), +44,1% YoY, MAPE 14,5% (pendapatan).",
    "Siapkan jawaban jujur soal data sintetik terkalibrasi.",
    "Untuk tiap dasbor, latih kalimat penutup: '…sehingga keputusannya adalah ___'.",
    "Bawa laptop dengan dashboard sudah terbuka; jangan bergantung koneksi.",
]:
    b = doc.add_paragraph(); b.paragraph_format.left_indent = Inches(0.2)
    rb = b.add_run("✓  " + line); rb.font.size = Pt(10.5); rb.font.color.rgb = NAVY

doc.save(OUT)
print("SAVED:", OUT)
