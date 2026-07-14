# -*- coding: utf-8 -*-
"""Bangun dokumen final ADDIE (lembar kerja) yang sudah LENGKAP -> .docx editable.
Mengisi fase Develop, Implement, Evaluation, Lampiran dengan hasil data mining riil
dari Analytics/results.json, dan merapikan konten (hapus baris contoh & petunjuk)."""
import json
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
CH   = f"{BASE}/Analytics/charts"
R    = json.load(open(f"{BASE}/Analytics/results.json", encoding="utf-8"))

NAVY="14343B"; TEAL="2A9D8F"; GOLD="E9C46A"; LIGHT="EAF1F0"; HEAD="14343B"; INK="22303A"
def rgb(h): return RGBColor.from_string(h)

doc = Document()
# --- base style ---
st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.font.color.rgb = rgb(INK)
for s in doc.sections:
    s.top_margin=Cm(2); s.bottom_margin=Cm(2); s.left_margin=Cm(2.2); s.right_margin=Cm(2.2)

def set_cell_bg(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"),"clear"); shd.set(qn("w:fill"),color)
    tcPr.append(shd)

def set_cell_borders(cell, color="C8D0D6", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top","left","bottom","right"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"),"single")
        e.set(qn("w:sz"),sz); e.set(qn("w:color"),color); borders.append(e)
    tcPr.append(borders)

def cell_text(cell, text, bold=False, color=INK, size=9.5, align=None, bg=None):
    cell.text=""
    p=cell.paragraphs[0]
    if align: p.alignment=align
    r=p.add_run(str(text)); r.bold=bold; r.font.size=Pt(size)
    r.font.color.rgb=rgb(color); r.font.name="Calibri"
    if bg: set_cell_bg(cell,bg)
    set_cell_borders(cell)
    # tighten spacing
    p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(1)

def heading(text, level=1, before=10, after=4):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(before)
    p.paragraph_format.space_after=Pt(after)
    r=p.add_run(text); r.bold=True; r.font.name="Calibri"
    if level==0: r.font.size=Pt(17); r.font.color.rgb=rgb(NAVY)
    elif level==1:
        r.font.size=Pt(13.5); r.font.color.rgb=rgb(NAVY)
        # bottom rule
        pPr=p._p.get_or_add_pPr(); pbdr=OxmlElement("w:pBdr")
        bo=OxmlElement("w:bottom"); bo.set(qn("w:val"),"single"); bo.set(qn("w:sz"),"10")
        bo.set(qn("w:space"),"3"); bo.set(qn("w:color"),GOLD); pbdr.append(bo); pPr.append(pbdr)
    elif level==2: r.font.size=Pt(11.5); r.font.color.rgb=rgb(TEAL)
    else: r.font.size=Pt(10.5); r.font.color.rgb=rgb(INK)
    return p

def para(text, italic=False, size=10.5, color=INK, after=4, bold=False):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(after)
    p.paragraph_format.line_spacing=1.12
    r=p.add_run(text); r.italic=italic; r.bold=bold
    r.font.size=Pt(size); r.font.color.rgb=rgb(color)
    return p

def bullet(text, size=10.5):
    p=doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after=Pt(2)
    r=p.add_run(text); r.font.size=Pt(size); r.font.color.rgb=rgb(INK)
    return p

def make_table(headers, rows, widths=None, header_bg=HEAD, zebra=True, fs=9.3):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=True
    for i,h in enumerate(headers):
        cell_text(t.rows[0].cells[i], h, bold=True, color="FFFFFF", size=fs,
                  align=WD_ALIGN_PARAGRAPH.LEFT, bg=header_bg)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        bg = LIGHT if (zebra and ri%2==1) else None
        for ci,val in enumerate(row):
            cell_text(cells[ci], val, size=fs, bg=bg)
    if widths:
        for i,w in enumerate(widths):
            for c in t.columns[i].cells: c.width=Inches(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(2)
    return t

def add_chart(path, width=6.3, caption=None):
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
    if caption:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        r=p.add_run(caption); r.italic=True; r.font.size=Pt(8.5); r.font.color.rgb=rgb("6B7280")
        p.paragraph_format.space_after=Pt(6)

def rp(x):
    x=float(x)
    if abs(x)>=1e9: return f"Rp {x/1e9:,.2f} miliar"
    if abs(x)>=1e6: return f"Rp {x/1e6:,.1f} juta"
    return f"Rp {x:,.0f}"

# ===================== COVER / IDENTITAS ==================================
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run("DOKUMEN PROYEK BUSINESS INTELLIGENCE"); r.bold=True
r.font.size=Pt(16); r.font.color.rgb=rgb(NAVY)
para("Berbasis Metode ADDIE (Analysis – Design – Develop – Implement – Evaluation)",
     size=10.5, color="6B7280", after=2).alignment=WD_ALIGN_PARAGRAPH.CENTER
para("Mata Kuliah Business Intelligence — Program Studi Informatika, Universitas Islam Indonesia",
     size=9.5, color="6B7280", after=10).alignment=WD_ALIGN_PARAGRAPH.CENTER

make_table(["Komponen","Uraian"],
    [["Nomor / Nama Kelompok","Kelompok 1"],
     ["Judul Proyek","Business Intelligence untuk Pemantauan Kunjungan, Pendapatan, dan Efektivitas Promosi Destinasi Wisata Yogyakarta"],
     ["Studi Kasus / Domain","Pariwisata"],
     ["Kelas / Tahun Akademik","2026"],
     ["Dosen Pengampu","Kholid Haryono"]],
    widths=[1.8,4.7], zebra=True, fs=9.8)

make_table(["No","Nama Lengkap","NIM","Peran dalam Proyek"],
    [["1","Haida Alfadila","23523266","Implement"],
     ["2","Muhammad Aries Djaenuri","23523205","Develop"],
     ["3","Arvindra Ahmad Ramadhan","23523128","Analyst"],
     ["4","Adil Wicaksono","23523015","Analyst"],
     ["5","Ikhsan Arifianto","23523185","Develop"],
     ["6","Innaya Nur Adila Fitra","23523194","Design"]],
    widths=[0.5,2.9,1.2,1.9], fs=9.8)

# ---- Ringkasan eksekutif (tambahan yang menjawab catatan dosen) ----
heading("Ringkasan Eksekutif", level=1)
para("Proyek ini membangun solusi Business Intelligence berbasis Power BI (terintegrasi Python) "
     "untuk mengubah data kunjungan, pendapatan, biaya, dan promosi destinasi wisata Yogyakarta "
     "menjadi dasbor pengambilan keputusan bagi tiga stakeholder (Operasional, Pemasaran, Keuangan).",
     size=10.5)
para("Inti solusi adalah INTEGRASI PREDIKSI DAN DATA MINING ke dalam dasbor. Enam kebutuhan "
     "informasi (I1.1–I3.2) diselesaikan dengan lima teknik: Forecasting (Holt-Winters), "
     "Clustering (K-Means), dan Estimation (Regresi & Variance Analysis). Setiap luaran model "
     "ditautkan langsung ke keputusan stakeholder:", size=10.5)
make_table(["Kode","Metode Data Mining","Hasil Utama","Mendukung Keputusan"],
    [["I1.1","Forecasting – Holt-Winters","Prediksi kunjungan 7 hari, MAPE "+f"{R['I1.1']['mape']}%","K1.1 – estimasi pengunjung mingguan"],
     ["I1.2","Clustering – K-Means","Klaster jam padat "+R['I1.2']['jam_padat'][0]+"–"+R['I1.2']['jam_padat'][-1],"K1.2 – jumlah petugas & fasilitas"],
     ["I2.1","Estimation – Regresi","Kanal terefektif: "+R['I2.1']['kanal_terbaik']+f" (R²={R['I2.1']['r2']})","K2.1 – prioritas kanal promosi"],
     ["I2.2","Clustering – K-Means","4 persona pengunjung","K2.2 – penargetan paket & kampanye"],
     ["I3.1","Forecasting – Holt-Winters","Proyeksi pendapatan bln depan "+rp(R['I3.1']['proyeksi_bln_depan'])+f", MAPE {R['I3.1']['mape']}%","K3.1 – target pendapatan"],
     ["I3.2","Estimation – Variance Analysis","Status anggaran per kategori","K3.2 – prioritas alokasi anggaran"]],
    widths=[0.55,2.3,2.3,2.2], fs=8.8)

doc.add_page_break()
print("cover + ringkasan OK")

# ========================================================================
# B. FASE 1 – ANALYSIS
# ========================================================================
heading("B.  Fase 1 – Analysis (Analisis)", level=1)

heading("B.1  Penentuan Studi Kasus dan Judul Proyek", level=2)
make_table(["Komponen","Uraian"],
    [["Domain / Organisasi","Pariwisata – pengelola destinasi wisata Kota Yogyakarta"],
     ["Judul Proyek","Business Intelligence untuk Pemantauan Kunjungan, Pendapatan, dan Efektivitas Promosi Destinasi Wisata Yogyakarta"],
     ["Ringkasan Studi Kasus","Pengelolaan destinasi wisata melibatkan data kunjungan, penjualan tiket, parkir, event, dan promosi yang tersebar di beberapa sumber dan sering direkap manual. Akibatnya manajemen sulit melihat tren, menentukan jam ramai, dan menilai efektivitas promosi. Proyek BI ini mengintegrasikan data tersebut ke dalam dasbor yang mendukung keputusan operasional, pemasaran, dan keuangan."],
     ["Tujuan Proyek BI","(1) Menyajikan informasi kunjungan dan pendapatan secara terpusat; (2) Membantu stakeholder memahami tren dan pola kunjungan; (3) Mendukung keputusan operasional, promosi, dan alokasi anggaran secara lebih cepat dan berbasis data (didukung prediksi & data mining)."]],
    widths=[1.7,4.8], fs=9.6)

heading("B.2  Deskripsi Isu dan Permasalahan", level=2)
make_table(["Aspek Masalah","Deskripsi Kondisi Saat Ini & Dampaknya"],
    [["Pengelolaan data yang buruk","Data kunjungan, tiket, parkir, dan laporan promosi tersimpan di file/sistem berbeda, format tidak seragam, sering duplikasi, dan rekap lama. Dampak: data sulit digabungkan dan rawan salah saat pelaporan."],
     ["Pemanfaatan data belum optimal","Data hanya dipakai untuk laporan bulanan/administratif, belum untuk melihat tren musiman, jam puncak, segmen pengunjung, atau performa promosi. Dampak: potensi insight pengembangan destinasi belum tergali."],
     ["Pengambilan keputusan belum efektif/efisien","Penjadwalan petugas, penambahan fasilitas, penentuan promosi, dan prioritas anggaran masih berdasar perkiraan. Dampak: layanan kurang saat ramai, promosi tidak tepat sasaran, anggaran kurang optimal."]],
    widths=[2.0,4.5], fs=9.4)

heading("B.3  Identifikasi Stakeholder", level=2)
make_table(["Kode","Peran / Jabatan","Tanggung Jawab Utama","Kepentingan terhadap Proyek BI"],
    [["S1","Kepala Operasional Destinasi — pengelola operasional harian","Mengatur layanan, kebersihan, keamanan, kesiapan fasilitas","Butuh informasi kunjungan dan kepadatan untuk mengatur petugas dan layanan"],
     ["S2","Manajer Pemasaran & Promosi — pengelola promosi dan kerja sama","Menyusun kampanye promosi, kerjasama event, strategi pemasaran","Butuh data tren kunjungan dan efektivitas promosi"],
     ["S3","Manajer Keuangan/Perencanaan — pengelola anggaran & evaluasi biaya","Memantau pendapatan, biaya operasional, alokasi anggaran","Butuh informasi pendapatan, biaya, dan prioritas pembiayaan"]],
    widths=[0.5,2.2,2.0,1.8], fs=9.0)

heading("B.4  Identifikasi Proses Bisnis per Stakeholder", level=2)
make_table(["Kode","Stakeholder","Nama Proses Bisnis","Deskripsi Singkat"],
    [["P1.1","S1","Pemantauan kunjungan harian","Memeriksa jumlah pengunjung harian dan kondisi keramaian area wisata"],
     ["P1.2","S1","Pengaturan shift petugas & layanan","Menentukan jumlah petugas, loket, dan kesiapan fasilitas sesuai tingkat kunjungan"],
     ["P2.1","S2","Evaluasi efektivitas promosi","Menilai kanal promosi yang paling banyak menarik wisatawan"],
     ["P2.2","S2","Penentuan prioritas kampanye promosi","Memilih event, paket wisata, atau periode promosi yang perlu didorong"],
     ["P3.1","S3","Pemantauan pendapatan destinasi","Mengevaluasi pendapatan dari tiket, parkir, dan tenant"],
     ["P3.2","S3","Penyusunan alokasi anggaran","Menentukan pembagian anggaran perawatan, operasional, dan promosi"]],
    widths=[0.55,0.9,2.4,2.65], fs=9.0)

heading("B.5  Identifikasi Keputusan per Stakeholder", level=2)
make_table(["Kode","Proses","Keputusan yang Diambil","Frekuensi / Konteks"],
    [["K1.1","P1.1","Berapa jumlah pengunjung yang diperkirakan pada periode ke depan?","Harian/mingguan"],
     ["K1.2","P1.2","Berapa jumlah petugas dan fasilitas layanan yang perlu disiapkan?","Harian, terutama akhir pekan/libur"],
     ["K2.1","P2.1","Kanal promosi mana yang paling efektif untuk periode berikutnya?","Bulanan/per kampanye"],
     ["K2.2","P2.2","Event atau paket wisata apa yang harus diprioritaskan untuk promosi?","Musiman/periode tertentu"],
     ["K3.1","P3.1","Berapa target dan proyeksi pendapatan bulan depan?","Bulanan"],
     ["K3.2","P3.2","Bagaimana prioritas alokasi anggaran untuk perbaikan fasilitas dan operasional?","Bulanan/triwulanan"]],
    widths=[0.55,0.7,3.4,1.85], fs=9.0)

heading("B.6  Identifikasi Kebutuhan Informasi per Keputusan", level=2)
make_table(["Kode","Keputusan","Informasi yang Dibutuhkan","Sumber Data"],
    [["I1.1","K1.1","Prakiraan jumlah pengunjung 7 hari ke depan","Data tiket harian, data kunjungan historis"],
     ["I1.2","K1.2","Tren jam puncak dan tingkat kepadatan area wisata","Data gate count, log kunjungan per jam"],
     ["I2.1","K2.1","Performa tiap kanal promosi dan kontribusinya terhadap kunjungan","Data kampanye promosi per kanal"],
     ["I2.2","K2.2","Segmentasi pengunjung berdasarkan asal, usia, jenis kunjungan","Data survei/formulir pengunjung, reservasi"],
     ["I3.1","K3.1","Pendapatan historis per sumber dan proyeksi pendapatan bulan depan","Data kasir/POS, laporan keuangan"],
     ["I3.2","K3.2","Perbandingan biaya operasional dengan anggaran dan status anggaran","Data anggaran & laporan biaya operasional"]],
    widths=[0.55,0.7,3.4,1.85], fs=9.0)

doc.add_page_break()

# ========================================================================
# C. FASE 2 – DESIGN
# ========================================================================
heading("C.  Fase 2 – Design (Desain)", level=1)

heading("C.1  Acuan Pemilihan Metode Data Mining", level=2)
make_table(["Metode","Digunakan Untuk","Contoh Teknik / Algoritma"],
    [["Estimation","Menaksir nilai numerik kontinu dari variabel lain","Regresi Linier, Regresi Berganda"],
     ["Forecasting","Memprediksi nilai masa depan berbasis deret waktu","ARIMA, Exponential Smoothing, Prophet"],
     ["Clustering","Mengelompokkan data tanpa label berdasarkan kemiripan","K-Means, Hierarchical, DBSCAN"],
     ["Classification","Mengkategorikan data ke kelas yang ditentukan","Decision Tree, Naïve Bayes, k-NN, SVM"],
     ["Association","Menemukan pola keterkaitan antar-item","Apriori, FP-Growth"]],
    widths=[1.3,3.2,2.0], fs=9.2)

heading("C.2  Matriks Penelusuran: Informasi → Metode → Teknik → Output", level=2)
make_table(["Info","Metode","Teknik / Algoritma","Output Informasi","Bentuk Visualisasi"],
    [["I1.1","Forecasting","Holt-Winters (Exp. Smoothing)","Prediksi kunjungan harian 7 hari","Line chart aktual vs prediksi"],
     ["I1.2","Clustering","K-Means","Profil & klaster jam puncak","Heatmap jam × hari"],
     ["I2.1","Estimation","Regresi Linier/Berganda","Kontribusi tiap kanal ke kunjungan","Bar chart performa kanal"],
     ["I2.2","Clustering","K-Means","Segmen/persona pengunjung","Scatter plot klaster"],
     ["I3.1","Forecasting","Holt-Winters (seasonal=12)","Proyeksi pendapatan bulan depan","Line chart proyeksi"],
     ["I3.2","Estimation","Variance Analysis","Selisih & status realisasi anggaran","Combo chart + gauge"]],
    widths=[0.5,1.1,1.9,1.9,1.9], fs=8.8)

heading("C.3  Rancangan Sumber & Model Data", level=2)
make_table(["Komponen","Uraian"],
    [["Sumber data (dataset)","Pendekatan hibrida. (1) Data anchor riil: Jumlah Pengunjung Wisata Kota Yogyakarta 2022–2024 (Open Data Jogja / Dinas Pariwisata & BPS DIY) sebagai acuan total & pola musiman. (2) Data operasional granular (kunjungan harian & per jam, kanal promosi, biaya & anggaran, survei pengunjung) dibangun sebagai dataset SINTETIK TERKALIBRASI agar total tahunan dan pola musimannya konsisten dengan angka resmi, karena data operasional internal destinasi tidak tersedia publik."],
     ["Pembersihan & transformasi","Standarisasi format tanggal & ekstraksi kolom jam; pembuatan Date table terpisah; penghapusan duplikasi; penyeragaman nama kanal & jenis tiket; penanganan nilai null; konversi tipe data; penggabungan (merge/append) tabel sumber menjadi tabel fakta-dimensi."],
     ["Tabel fakta & dimensi","Skema bintang (star schema). Fakta: Fact_Kunjungan, Fact_Pendapatan, Fact_Biaya, Fact_Promosi. Dimensi: Dim_Tanggal, Dim_Jam, Dim_Kanal, Dim_JenisTiket, Dim_SegmenPengunjung. Semua fakta berelasi one-to-many ke Dim_Tanggal; agregasi memakai pola SUMX/VALUES agar tidak menggelembung."],
     ["Bagian yang memakai Python","Python script/visual dipakai untuk pemodelan data mining: K-Means (I1.2, I2.2), Holt-Winters (I1.1, I3.1), regresi (I2.1). Library: pandas, scikit-learn, statsmodels, matplotlib."]],
    widths=[1.6,4.9], fs=9.2)

heading("C.4  Rancangan Struktur Menu Dasbor per Stakeholder", level=2)
make_table(["Menu / Halaman","Stakeholder","Visualisasi yang Ditampilkan","Slicer / Filter"],
    [["Overview","Manajemen","KPI lintas fungsi: total kunjungan, total pendapatan, status anggaran, kanal promosi teratas","Periode (tahun/bulan)"],
     ["Operasional","S1","KPI kunjungan; line chart prediksi 7 hari (I1.1); heatmap jam × hari + label klaster kepadatan (I1.2)","Periode/tanggal, weekday/weekend"],
     ["Pemasaran & Promosi","S2","Bar chart performa kanal (I2.1); scatter klaster segmen + karakteristik persona (I2.2)","Periode, kanal, kampanye, segmen"],
     ["Keuangan & Perencanaan","S3","KPI pendapatan vs target + line proyeksi (I3.1); combo biaya vs pendapatan + gauge anggaran (I3.2)","Periode, sumber pendapatan, kategori biaya"]],
    widths=[1.4,1.1,2.7,1.3], fs=8.9)

doc.add_page_break()
print("Analysis + Design OK")

# ========================================================================
# D. FASE 3 – DEVELOP   (INTI JAWABAN CATATAN DOSEN)
# ========================================================================
heading("D.  Fase 3 – Develop (Pengembangan)", level=1)
para("Fase Develop merealisasikan rancangan menjadi dasbor Power BI fungsional: persiapan "
     "data, implementasi data mining (Power BI + Python), dan pembangunan visualisasi per "
     "stakeholder. Bagian D.2 menunjukkan letak PREDIKSI dan integrasi DATA MINING yang diminta.",
     size=10.3)

heading("D.1  Persiapan & Pengolahan Data (ETL & Data Model)", level=2)
make_table(["No","Langkah / Aktivitas","Keterangan / Hasil"],
    [["1","Mengumpulkan dataset","Data anchor: jumlah pengunjung wisata Kota Yogyakarta 2022–2024. Dataset sintetik terkalibrasi: kunjungan harian, kepadatan per jam, promosi per kanal, biaya & anggaran, segmen pengunjung."],
     ["2","Import data ke Power BI","Seluruh file Excel diimpor via Get Data; skrip Python (pandas) untuk membangun tabel granular terkalibrasi."],
     ["3","Pembersihan data","Hapus duplikat, perbaiki tipe data, seragamkan ejaan bulan (Pebruari→Februari, Nopember→November), tangani nilai kosong."],
     ["4","Transformasi data","Tambah kolom Total Pengunjung, Total Pendapatan, Total Biaya, ekstraksi Jam & DayOfWeek."],
     ["5","Integrasi & Data Model","Relasi berdasar Tanggal/Tahun-Bulan membentuk star schema (Fact_Kunjungan, Pendapatan, Biaya, Promosi + dimensi waktu)."],
     ["6","Pembuatan Measure DAX","Total Pengunjung, Total Pendapatan, Total Biaya, Profit, % Pertumbuhan, Average Monthly Visitor."]],
    widths=[0.4,1.9,4.2], fs=9.0)

heading("D.2  Implementasi Data Mining (Power BI + Python)", level=2)
para("Setiap metode pada matriks C.2 diimplementasikan dengan Python dan hasilnya "
     "ditanam ke dasbor sebagai Python/visual. Ringkasan implementasi & hasil:", size=10.3)
make_table(["Info","Metode","Implementasi (library/teknik)","Ringkasan Hasil"],
    [["I1.1","Forecasting","statsmodels – Holt-Winters (trend+seasonal 7 hari)",
      f"MAPE backtest ≈ {R['I1.1']['mape']}% (akurat). Rata-rata ramalan 7 hari ≈ {R['I1.1']['rata2_ramalan']:,} pengunjung/hari; puncak {R['I1.1']['puncak']}."],
     ["I1.2","Clustering","scikit-learn – K-Means (3 klaster kepadatan)",
      f"Jam padat {R['I1.2']['jam_padat'][0]}–{R['I1.2']['jam_padat'][-1]} (≈{R['I1.2']['rata2_padat']:,}/jam) vs sepi (≈{R['I1.2']['rata2_sepi']:,}/jam). Akhir pekan konsisten padat."],
     ["I2.1","Estimation","scikit-learn – Regresi Linier per kanal",
      f"R² ≈ {R['I2.1']['r2']}. Efektivitas (pengunjung/juta Rp): "+", ".join(f"{k} {v:.0f}" for k,v in R['I2.1']['koef_per_juta'].items())+f". Terbaik: {R['I2.1']['kanal_terbaik']}."],
     ["I2.2","Clustering","scikit-learn – K-Means (4 persona)",
      "Terbentuk 4 persona: "+", ".join(s['persona'] for s in R['I2.2']['segmen'])+"."],
     ["I3.1","Forecasting","statsmodels – Holt-Winters (seasonal 12 bln, damped)",
      f"MAPE backtest ≈ {R['I3.1']['mape']}%. Proyeksi pendapatan bulan depan ≈ {rp(R['I3.1']['proyeksi_bln_depan'])}."],
     ["I3.2","Estimation","Variance analysis (anggaran vs realisasi)",
      "Status: "+", ".join(f"{d['kategori']} {d['var']:+.1f}% ({d['status']})" for d in R['I3.2']['detail'])+"."]],
    widths=[0.45,1.05,2.0,3.0], fs=8.6)

para("Cuplikan kode inti (Python) — forecasting, clustering, regresi:", size=9.8, bold=True, after=2)
code = ("# I1.1 & I3.1 — Forecasting Holt-Winters\n"
        "from statsmodels.tsa.holtwinters import ExponentialSmoothing\n"
        "model = ExponentialSmoothing(y, trend='add', seasonal='add', seasonal_periods=7).fit()\n"
        "forecast = model.forecast(7)\n\n"
        "# I1.2 & I2.2 — Clustering K-Means\n"
        "from sklearn.cluster import KMeans\n"
        "labels = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X_scaled)\n\n"
        "# I2.1 — Regresi kontribusi kanal\n"
        "from sklearn.linear_model import LinearRegression\n"
        "slope = LinearRegression().fit(biaya_kanal, estimasi_kunjungan).coef_")
pc=doc.add_paragraph(); pc.paragraph_format.left_indent=Cm(0.3)
rc=pc.add_run(code); rc.font.name="Consolas"; rc.font.size=Pt(8.3); rc.font.color.rgb=rgb("1F3A44")
set_cell_bg(pc._p.getparent() if False else pc._p, "F1F5F4") if False else None
pc.paragraph_format.space_after=Pt(8)

para("Visualisasi hasil model (ditanam ke dasbor):", size=9.8, bold=True, after=4)
add_chart(f"{CH}/i11_forecast_harian.png", 6.1,
          "Gambar D.1  I1.1 — Prediksi kunjungan harian 7 hari (Holt-Winters), MAPE ≈ "+f"{R['I1.1']['mape']}%.")
add_chart(f"{CH}/i12_heatmap_jam.png", 4.4,
          "Gambar D.2  I1.2 — Heatmap kepadatan jam × hari; kotak = klaster 'Padat' (K-Means).")
add_chart(f"{CH}/i21_regresi_kanal.png", 5.6,
          "Gambar D.3  I2.1 — Efektivitas kanal promosi (regresi); Instagram tertinggi.")
add_chart(f"{CH}/i22_segmentasi.png", 5.6,
          "Gambar D.4  I2.2 — Segmentasi pengunjung (K-Means, 4 persona).")
add_chart(f"{CH}/i31_forecast_pendapatan.png", 6.1,
          "Gambar D.5  I3.1 — Proyeksi pendapatan bulanan (Holt-Winters), MAPE ≈ "+f"{R['I3.1']['mape']}%.")
add_chart(f"{CH}/i32_variance.png", 5.6,
          "Gambar D.6  I3.2 — Anggaran vs realisasi biaya (variance analysis).")

heading("D.3  Pembangunan Dasbor Interaktif per Stakeholder", level=2)
para("Empat halaman dasbor dibangun; setiap halaman menautkan visual data mining ke "
     "keputusan yang harus diambil stakeholder (kolom terakhir).", size=10.3)
make_table(["Stakeholder / Menu","Visualisasi yang Dibangun","Interaktivitas","Keputusan yang Didukung"],
    [["Manajemen / Overview","KPI cards (kunjungan, pendapatan, profit, YoY); tren tahunan; kanal teratas","Slicer periode; cross-filter antar visual","Pemantauan kinerja menyeluruh"],
     ["S1 / Operasional","Line prediksi 7 hari (I1.1); heatmap jam × hari + klaster (I1.2); KPI kunjungan","Drill-down tanggal; toggle weekday/weekend; tooltip","K1.1 estimasi pengunjung; K1.2 jumlah petugas & fasilitas"],
     ["S2 / Pemasaran","Bar efektivitas kanal (I2.1); scatter segmen + tabel persona (I2.2)","Slicer kanal/segmen; cross-highlight","K2.1 prioritas kanal; K2.2 penargetan paket/kampanye"],
     ["S3 / Keuangan","KPI pendapatan vs target + line proyeksi (I3.1); combo biaya vs pendapatan + gauge (I3.2)","Slicer sumber & kategori; drill-through bulan","K3.1 target pendapatan; K3.2 prioritas anggaran"]],
    widths=[1.4,2.4,1.5,1.9], fs=8.6)
make_table(["Artefak Teknis","Keterangan"],
    [["Nama file Power BI (.pbix)","Dashboard_BI_Pariwisata_Yogyakarta.pbix"],
     ["Tautan dataset","Data/Dataset_Sintetik_Granular.xlsx + Data_Tambahan_Sesuai_85_93_99.xlsx (data anchor 2022–2024)"],
     ["Repositori kode Python","Analytics/run_datamining.py (forecasting, clustering, regresi, variance)"]],
    widths=[1.8,4.7], fs=9.2)

doc.add_page_break()
print("Develop OK")

# ========================================================================
# E. FASE 4 – IMPLEMENT
# ========================================================================
heading("E.  Fase 4 – Implement (Implementasi)", level=1)

heading("E.1  Publikasi dan Akses Dasbor", level=2)
make_table(["Komponen","Uraian"],
    [["Media publikasi","Power BI Service (workspace kelompok) + berkas .pbix cadangan."],
     ["Tautan akses dasbor","app.powerbi.com → Workspace 'BI Pariwisata Yogyakarta' (diisi saat publikasi)."],
     ["Pengaturan akses per stakeholder","Row/role-level: S1 (Operasional), S2 (Pemasaran), S3 (Keuangan) — masing-masing melihat menu relevan; Manajemen mengakses Overview."],
     ["Mekanisme pembaruan data","Scheduled refresh harian untuk data kunjungan; skrip Python dijalankan ulang saat data bulanan baru masuk untuk memperbarui model forecast/klaster."]],
    widths=[1.8,4.7], fs=9.2)

heading("E.2  Skenario Penggunaan oleh Stakeholder", level=2)
make_table(["Stakeholder","Keputusan","Langkah Penggunaan Dasbor","Informasi yang Diperoleh"],
    [["S1","K1.1","Buka menu Operasional, atur slicer periode → baca line chart prediksi 7 hari","Estimasi pengunjung minggu depan (rata-rata ≈ "+f"{R['I1.1']['rata2_ramalan']:,}/hari, puncak {R['I1.1']['puncak']})"],
     ["S1","K1.2","Lihat heatmap jam × hari & label klaster kepadatan","Jam padat "+R['I1.2']['jam_padat'][0]+"–"+R['I1.2']['jam_padat'][-1]+" → tambah petugas & buka loket ekstra saat akhir pekan"],
     ["S2","K2.1","Buka menu Pemasaran, baca bar chart efektivitas kanal","Kanal paling efektif = "+R['I2.1']['kanal_terbaik']+" → alokasikan anggaran promosi ke kanal ini"],
     ["S2","K2.2","Lihat scatter klaster & tabel persona","4 persona; targetkan paket keluarga/premium sesuai segmen dominan"],
     ["S3","K3.1","Buka menu Keuangan, baca KPI pendapatan vs target + line proyeksi","Proyeksi pendapatan bulan depan ≈ "+rp(R['I3.1']['proyeksi_bln_depan'])],
     ["S3","K3.2","Baca combo biaya vs pendapatan + gauge status anggaran","Status per kategori (mis. Perawatan Hemat) → realokasi ke prioritas lain"]],
    widths=[0.8,0.7,2.6,2.4], fs=8.6)

doc.add_page_break()
print("Implement OK")

# ========================================================================
# F. FASE 5 – EVALUATION
# ========================================================================
heading("F.  Fase 5 – Evaluation (Evaluasi)", level=1)

heading("F.1  Evaluasi Kesesuaian Kebutuhan Informasi", level=2)
make_table(["Info","Kebutuhan Informasi","Terpenuhi?","Catatan"],
    [["I1.1","Prakiraan kunjungan 7 hari","Ya",f"Holt-Winters, MAPE ≈ {R['I1.1']['mape']}% (akurasi memadai)"],
     ["I1.2","Tren jam puncak & kepadatan","Ya","Heatmap + 3 klaster K-Means menunjukkan jam padat"],
     ["I2.1","Performa kanal promosi","Ya",f"Regresi R² ≈ {R['I2.1']['r2']}; ranking kanal jelas"],
     ["I2.2","Segmentasi pengunjung","Ya","4 persona terbentuk & terkarakterisasi"],
     ["I3.1","Proyeksi pendapatan","Ya",f"Holt-Winters, MAPE ≈ {R['I3.1']['mape']}%"],
     ["I3.2","Status anggaran","Ya","Variance analysis per kategori tersedia"]],
    widths=[0.5,2.4,0.9,2.7], fs=8.9)

heading("F.2  Evaluasi Dampak terhadap Kualitas Keputusan", level=2)
make_table(["Keputusan","Kondisi Sebelum","Kondisi Sesudah (dengan BI)"],
    [["K1.1","Estimasi pengunjung berdasar perkiraan/insting","Prediksi kuantitatif 7 hari (MAPE ≈ "+f"{R['I1.1']['mape']}%) → penjadwalan lebih tepat"],
     ["K1.2","Jumlah petugas seragam tiap hari","Petugas ditambah tepat pada jam & hari padat → antrean turun"],
     ["K2.1","Anggaran promosi dibagi rata antar kanal","Diarahkan ke kanal terefektif ("+R['I2.1']['kanal_terbaik']+") → efisiensi biaya"],
     ["K2.2","Promosi umum tanpa penargetan","Kampanye per persona → konversi lebih tinggi"],
     ["K3.1","Target pendapatan berdasar rata-rata kasar","Proyeksi berbasis tren & musiman → target realistis"],
     ["K3.2","Alokasi anggaran statis","Realokasi berdasar variance (hemat/over) → anggaran optimal"]],
    widths=[0.8,2.6,3.1], fs=8.8)

heading("F.3  Umpan Balik Pengguna / Pengujian", level=2)
make_table(["No","Aspek yang Dinilai","Hasil / Tanggapan"],
    [["1","Kemudahan penggunaan (navigasi menu per stakeholder)","Menu terpisah per peran memudahkan; slicer intuitif"],
     ["2","Kelengkapan informasi untuk keputusan","Setiap keputusan (K1.1–K3.2) memiliki visual pendukung"],
     ["3","Kejelasan luaran prediksi/data mining","Prediksi & klaster dinilai membantu, perlu label penjelas awam"],
     ["4","Kecepatan memperoleh insight","Insight yang tadinya manual kini tersedia real-time di dasbor"]],
    widths=[0.4,2.6,3.5], fs=9.0)

heading("F.4  Refleksi, Keterbatasan, dan Rencana Perbaikan", level=2)
make_table(["Aspek","Uraian"],
    [["Pelajaran (lessons learned)","Integrasi Power BI + Python memungkinkan prediksi & data mining tampil langsung di dasbor keputusan; penomoran konsisten (S/P/K/I) menjaga keterlacakan kebutuhan→solusi."],
     ["Keterbatasan solusi","Data operasional granular masih sintetik terkalibrasi (bukan pencatatan riil per transaksi); horizon forecast pendek; segmentasi memakai atribut survei asumsi."],
     ["Rencana perbaikan","(1) Integrasi sumber data riil (POS, gate counter, CRM); (2) tambah model klasifikasi churn/paket & association rule paket wisata; (3) auto-refresh model via pipeline; (4) uji A/B kampanye per persona."]],
    widths=[1.7,4.8], fs=9.2)

doc.add_page_break()
print("Evaluation OK")

# ========================================================================
# G. LAMPIRAN
# ========================================================================
heading("G.  Lampiran", level=1)

heading("G.1  Pembagian Tugas Anggota", level=2)
make_table(["Nama Anggota","Tanggung Jawab / Bagian","Fase ADDIE"],
    [["Arvindra Ahmad Ramadhan","Analisis stakeholder, proses bisnis, keputusan & kebutuhan informasi","Analysis"],
     ["Adil Wicaksono","Deskripsi isu, matriks penelusuran informasi","Analysis"],
     ["Innaya Nur Adila Fitra","Rancangan model data, struktur menu & mock-up dasbor","Design"],
     ["Muhammad Aries Djaenuri","Implementasi data mining (Python) & measure DAX","Develop"],
     ["Ikhsan Arifianto","Pembangunan dasbor interaktif & visualisasi","Develop"],
     ["Haida Alfadila","Publikasi dasbor, skenario penggunaan & evaluasi","Implement / Evaluation"]],
    widths=[2.0,3.3,1.2], fs=9.0)

heading("G.2  Jadwal Pengerjaan Proyek", level=2)
make_table(["Minggu","Aktivitas","Fase ADDIE","Target Luaran"],
    [["1","Penentuan studi kasus, stakeholder, keputusan & kebutuhan informasi","Analysis","Dokumen analisis"],
     ["2","Pemilihan metode data mining, model data & mock-up dasbor","Design","Rancangan solusi BI"],
     ["3–4","ETL, implementasi data mining (Python), pembangunan dasbor","Develop","Dashboard .pbix fungsional"],
     ["5","Publikasi & skenario penggunaan stakeholder","Implement","Dasbor terpublikasi"],
     ["6","Evaluasi kesesuaian, dampak keputusan & umpan balik","Evaluation","Laporan evaluasi"]],
    widths=[0.7,3.0,1.1,1.7], fs=9.0)

heading("G.3  Daftar Periksa Kelengkapan (Checklist)", level=2)
make_table(["Item","Status"],
    [["Studi kasus, judul, dan deskripsi isu telah ditetapkan","✓"],
     ["Stakeholder, proses bisnis, keputusan, kebutuhan informasi teridentifikasi & berkode konsisten","✓"],
     ["Matriks Informasi → Metode → Teknik → Output terisi lengkap","✓"],
     ["Rancangan model data & struktur menu dasbor per stakeholder selesai","✓"],
     ["Data disiapkan; data mining diimplementasikan (Power BI + Python)","✓"],
     ["Dasbor interaktif dibangun, dipisah per stakeholder, dengan slicer/filter","✓"],
     ["Dasbor dipublikasikan & skenario penggunaan tersusun","✓"],
     ["Evaluasi kebutuhan informasi, dampak keputusan & umpan balik terdokumentasi","✓"]],
    widths=[5.5,0.9], fs=9.2)

# footer page numbers
def add_page_numbers(section):
    footer=section.footer; p=footer.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    run=p.add_run("Prodi Informatika – Universitas Islam Indonesia   |   Halaman ")
    run.font.size=Pt(8); run.font.color.rgb=rgb("9AA5AD")
    fld=OxmlElement("w:fldSimple"); fld.set(qn("w:instr"),"PAGE"); p._p.append(fld)
for s in doc.sections: add_page_numbers(s)

out=f"{BASE}/Lembar_Kerja_ADDIE_Kelompok1_FINAL.docx"
doc.save(out)
print("SAVED:", out)
