# -*- coding: utf-8 -*-
"""Bangun ulang PPT proyek BI: profesional, minim teks, dengan slide Develop/
Implement/Evaluation yang menampilkan prediksi & data mining + dukungan keputusan.
Sumber angka: Analytics/results.json."""
import json
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE=r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
CH=f"{BASE}/Analytics/charts"
R=json.load(open(f"{BASE}/Analytics/results.json",encoding="utf-8"))

# ---- palet ----
NAVY=RGBColor(0x14,0x34,0x3B); TEAL=RGBColor(0x2A,0x9D,0x8F)
GOLD=RGBColor(0xE9,0xC4,0x6A); ORANGE=RGBColor(0xF4,0xA2,0x61)
CORAL=RGBColor(0xE7,0x6F,0x51); INK=RGBColor(0x22,0x30,0x3A)
GREY=RGBColor(0x6B,0x72,0x80); LIGHT=RGBColor(0xF3,0xF7,0xF6)
LINE=RGBColor(0xDD,0xE5,0xE4); WHITE=RGBColor(0xFF,0xFF,0xFF)
CARD=RGBColor(0xF5,0xF8,0xF7); PALE=RGBColor(0xEC,0xF3,0xF1)
FONT="Calibri"; FONTH="Calibri"

prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
BLANK=prs.slide_layouts[6]
SW,SH=prs.slide_width,prs.slide_height

def rp(x):
    x=float(x)
    if abs(x)>=1e12: return f"Rp {x/1e12:.1f} T"
    if abs(x)>=1e9:  return f"Rp {x/1e9:.1f} M"
    if abs(x)>=1e6:  return f"Rp {x/1e6:.0f} Jt"
    return f"Rp {x:,.0f}"

def slide():
    s=prs.slides.add_slide(BLANK)
    bg=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,SW,SH)
    bg.fill.solid(); bg.fill.fore_color.rgb=WHITE; bg.line.fill.background()
    bg.shadow.inherit=False
    s.shapes._spTree.remove(bg._element); s.shapes._spTree.insert(2,bg._element)
    return s

def box(s,x,y,w,h):
    return s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))

def txt(tf,text,size=14,color=INK,bold=False,align=PP_ALIGN.LEFT,font=FONT,
        space_after=4,line=1.05,italic=False,first=False):
    p=tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment=align; p.space_after=Pt(space_after); p.line_spacing=line
    r=p.add_run(); r.text=text; f=r.font
    f.size=Pt(size); f.bold=bold; f.italic=italic; f.name=font; f.color.rgb=color
    return p

def rect(s,x,y,w,h,fill=None,lc=None,lw=1.0,shape=MSO_SHAPE.ROUNDED_RECTANGLE,rad=0.08,shadow=False):
    sp=s.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h))
    if fill is None: sp.fill.background()
    else: sp.fill.solid(); sp.fill.fore_color.rgb=fill
    if lc is None: sp.line.fill.background()
    else: sp.line.color.rgb=lc; sp.line.width=Pt(lw)
    sp.shadow.inherit=False
    if shadow: _soft_shadow(sp)
    try:
        if shape==MSO_SHAPE.ROUNDED_RECTANGLE:
            sp.adjustments[0]=rad
    except Exception: pass
    return sp

def _soft_shadow(sp):
    spPr=sp._element.spPr
    for old in spPr.findall(qn('a:effectLst')):   # buang effectLst kosong dari inherit=False
        spPr.remove(old)
    el=spPr.makeelement(qn('a:effectLst'),{}); spPr.append(el)
    sh=el.makeelement(qn('a:outerShdw'),
        {'blurRad':'90000','dist':'38100','dir':'5400000','rotWithShape':'0'})
    el.append(sh)
    clr=sh.makeelement(qn('a:srgbClr'),{'val':'8FA6A0'}); sh.append(clr)
    a=clr.makeelement(qn('a:alpha'),{'val':'42000'}); clr.append(a)

def fill_text(sp,lines):
    tf=sp.text_frame; tf.word_wrap=True
    tf.margin_left=Inches(0.14); tf.margin_right=Inches(0.14)
    tf.margin_top=Inches(0.1); tf.margin_bottom=Inches(0.08)
    for i,(t,kw) in enumerate(lines):
        txt(tf,t,first=(i==0),**kw)
    return tf

# --- header per slide konten ---
def header(s,kicker,title,accent=TEAL):
    rect(s,0,0,0.28,7.5,fill=accent,shape=MSO_SHAPE.RECTANGLE)
    # pill kicker
    pill=rect(s,0.6,0.5,len(kicker)*0.108+0.5,0.42,fill=accent,rad=0.5)
    tfp=pill.text_frame; tfp.word_wrap=False
    tfp.margin_top=Inches(0.02); tfp.margin_bottom=Inches(0.02)
    txt(tfp,kicker.upper(),size=11,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
    tb=box(s,0.58,0.98,12.2,0.9)
    txt(tb.text_frame,title,size=26,color=NAVY,bold=True,font=FONTH,first=True)
    # gold rule
    rect(s,0.62,1.72,1.6,0.05,fill=GOLD,shape=MSO_SHAPE.RECTANGLE)

def footer(s,n):
    tb=box(s,0.6,7.02,9,0.35)
    txt(tb.text_frame,"Kelompok 1  ·  BI Pemantauan Wisata Yogyakarta",
        size=8.5,color=GREY,first=True)
    tb2=box(s,12.3,7.02,0.8,0.35)
    txt(tb2.text_frame,str(n),size=9,color=GREY,align=PP_ALIGN.RIGHT,bold=True,first=True)

def chart(s,path,x,y,w):
    return s.shapes.add_picture(path,Inches(x),Inches(y),width=Inches(w))

def chart_h(s,path,x,y,h):   # placement dibatasi tinggi agar tidak menabrak footer
    return s.shapes.add_picture(path,Inches(x),Inches(y),height=Inches(h))

# card dengan judul + isi
def infocard(s,x,y,w,h,title,body,accent=TEAL,tsize=13,bsize=10.5,shadow=True):
    c=rect(s,x,y,w,h,fill=CARD,rad=0.06,shadow=shadow)
    rect(s,x,y,0.08,h,fill=accent,shape=MSO_SHAPE.RECTANGLE)
    tf=c.text_frame; tf.word_wrap=True
    tf.margin_left=Inches(0.2); tf.margin_right=Inches(0.16)
    tf.margin_top=Inches(0.14); tf.margin_bottom=Inches(0.1)
    txt(tf,title,size=tsize,color=NAVY,bold=True,first=True,space_after=3)
    if isinstance(body,str): body=[body]
    for b in body:
        txt(tf,b,size=bsize,color=INK,line=1.08,space_after=2)
    return c

# kpi tile besar
def kpi(s,x,y,w,h,value,label,accent=TEAL):
    c=rect(s,x,y,w,h,fill=NAVY,rad=0.09,shadow=True)
    tf=c.text_frame; tf.word_wrap=True; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    tf.margin_left=Inches(0.16); tf.margin_right=Inches(0.12)
    txt(tf,value,size=25,color=WHITE,bold=True,first=True,space_after=1,align=PP_ALIGN.LEFT)
    txt(tf,label,size=9.5,color=RGBColor(0xC7,0xD6,0xD2),align=PP_ALIGN.LEFT,line=1.0)
    rect(s,x,y+h-0.09,w,0.09,fill=accent,shape=MSO_SHAPE.RECTANGLE)
    return c

# panel "keputusan yang didukung"
def decision_panel(s,x,y,w,h,kode,text):
    c=rect(s,x,y,w,h,fill=PALE,rad=0.07,lc=TEAL,lw=1.0)
    tf=c.text_frame; tf.word_wrap=True
    tf.margin_left=Inches(0.16); tf.margin_right=Inches(0.14)
    tf.margin_top=Inches(0.1); tf.margin_bottom=Inches(0.08)
    txt(tf,f"▶  MENDUKUNG KEPUTUSAN  {kode}",size=10,color=TEAL,bold=True,first=True,space_after=2)
    txt(tf,text,size=11,color=INK,bold=True,line=1.08)
    return c
print("framework loaded")

# =======================================================================
# SLIDE 1 — COVER
# =======================================================================
s=slide()
# panel navy penuh kiri
rect(s,0,0,13.333,7.5,fill=NAVY,shape=MSO_SHAPE.RECTANGLE)
# aksen batik geometris
rect(s,0,6.9,13.333,0.6,fill=TEAL,shape=MSO_SHAPE.RECTANGLE)
rect(s,0,6.72,13.333,0.18,fill=GOLD,shape=MSO_SHAPE.RECTANGLE)
for i,(cx,col) in enumerate([(11.2,TEAL),(11.9,GOLD),(12.6,CORAL)]):
    rect(s,cx,0.6,0.5,0.5,fill=col,shape=MSO_SHAPE.OVAL)
tb=box(s,0.9,0.55,7,0.5)
txt(tb.text_frame,"BUSINESS INTELLIGENCE  ·  JULI 2026",size=13,color=GOLD,bold=True,first=True)
tb=box(s,0.85,1.9,11.6,3.2)
tf=tb.text_frame; tf.word_wrap=True
txt(tf,"Pemantauan Kunjungan, Pendapatan &",size=40,color=WHITE,bold=True,first=True,line=1.02,space_after=2)
txt(tf,"Efektivitas Promosi",size=40,color=WHITE,bold=True,line=1.02,space_after=2)
txt(tf,"Destinasi Wisata Yogyakarta",size=40,color=GOLD,bold=True,line=1.02)
tb=box(s,0.9,5.2,11,0.9)
tf=tb.text_frame; tf.word_wrap=True
txt(tf,"Solusi BI berbasis metode ADDIE — Power BI terintegrasi Python (prediksi & data mining)",
    size=14,color=RGBColor(0xC7,0xD6,0xD2),first=True,space_after=3)
txt(tf,"Dipersembahkan oleh Kelompok 1  ·  Informatika, Universitas Islam Indonesia",
    size=13,color=WHITE,bold=True)

# =======================================================================
# SLIDE 2 — ANGGOTA
# =======================================================================
s=slide()
header(s,"Tim","Anggota Kelompok 1",TEAL)
mem=[("Innaya Nur Adila Fitra","23523194","Design"),
     ("Haida Alfadila","23523266","Implement"),
     ("Muhammad Aries Djaenuri","23523205","Develop"),
     ("Adil Wicaksono","23523015","Analyst"),
     ("Arvindra Ahmad Ramadhan","23523128","Analyst"),
     ("Ikhsan Arifianto","23523185","Develop")]
cols_=[TEAL,GOLD,CORAL]
x0,y0,w,h,gx,gy=0.75,2.15,3.85,1.9,0.28,0.35
for i,(nm,nim,role) in enumerate(mem):
    r_,c_=divmod(i,3)
    x=x0+c_*(w+gx); y=y0+r_*(h+gy)
    card=rect(s,x,y,w,h,fill=CARD,rad=0.07,shadow=True)
    circ=rect(s,x+0.22,y+0.28,0.7,0.7,fill=cols_[i%3],shape=MSO_SHAPE.OVAL)
    tfc=circ.text_frame; tfc.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tfc,nm[0],size=22,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
    tb=box(s,x+1.05,y+0.28,w-1.2,h-0.5); tf=tb.text_frame; tf.word_wrap=True
    txt(tf,nm,size=13.5,color=NAVY,bold=True,first=True,space_after=2,line=1.0)
    txt(tf,nim,size=10.5,color=GREY,space_after=4)
    txt(tf,role,size=10.5,color=cols_[i%3],bold=True)
footer(s,2)

# =======================================================================
# SLIDE 3 — ALUR ADDIE (agenda visual)
# =======================================================================
s=slide()
header(s,"Kerangka","Metodologi ADDIE",NAVY)
phases=[("1","Analysis","Studi kasus, stakeholder, keputusan & kebutuhan informasi",TEAL),
        ("2","Design","Metode data mining, model data & struktur menu dasbor",GOLD),
        ("3","Develop","ETL, implementasi prediksi & data mining, dasbor interaktif",ORANGE),
        ("4","Implement","Publikasi dasbor & skenario penggunaan stakeholder",CORAL),
        ("5","Evaluation","Uji kesesuaian & dampak pada kualitas keputusan",NAVY)]
n=len(phases); w=2.28; gx=0.16; x0=0.72; y=2.5; h=3.0
for i,(num,t,d,col) in enumerate(phases):
    x=x0+i*(w+gx)
    card=rect(s,x,y,w,h,fill=CARD,rad=0.06,shadow=True)
    rect(s,x,y,w,0.55,fill=col,shape=MSO_SHAPE.RECTANGLE)
    circ=rect(s,x+w/2-0.42,y+0.75,0.84,0.84,fill=col,shape=MSO_SHAPE.OVAL,shadow=True)
    tfc=circ.text_frame; tfc.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tfc,num,size=26,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
    tb=box(s,x+0.12,y+1.75,w-0.24,h-1.9); tf=tb.text_frame; tf.word_wrap=True
    txt(tf,t,size=15,color=NAVY,bold=True,align=PP_ALIGN.CENTER,first=True,space_after=4)
    txt(tf,d,size=10,color=INK,align=PP_ALIGN.CENTER,line=1.1)
    if i<n-1:
        ar=rect(s,x+w-0.02,y+h/2-0.12,gx+0.05,0.24,fill=GOLD,shape=MSO_SHAPE.CHEVRON)
footer(s,3)
print("slides 1-3 OK")

# =======================================================================
# SLIDE 4 — ANALYSIS: Studi kasus & tujuan
# =======================================================================
s=slide()
header(s,"Analysis","Studi Kasus & Tujuan Proyek",TEAL)
# kiri: konteks
c=rect(s,0.72,2.15,6.1,4.4,fill=CARD,rad=0.05,shadow=True)
rect(s,0.72,2.15,0.08,4.4,fill=TEAL,shape=MSO_SHAPE.RECTANGLE)
tf=c.text_frame; tf.word_wrap=True; tf.margin_left=Inches(0.25); tf.margin_top=Inches(0.22)
tf.margin_right=Inches(0.2)
txt(tf,"KONTEKS",size=12,color=TEAL,bold=True,first=True,space_after=6)
txt(tf,"Data kunjungan, tiket, parkir, event, dan promosi destinasi tersebar di banyak sumber & direkap manual.",size=13.5,color=INK,line=1.2,space_after=8)
txt(tf,"Akibatnya manajemen sulit melihat tren, menentukan jam ramai, dan menilai efektivitas promosi.",size=13.5,color=INK,line=1.2,space_after=8)
txt(tf,"→ BI mengintegrasikan data menjadi dasbor pengambilan keputusan.",size=13.5,color=NAVY,bold=True,line=1.2)
# kanan: 3 tujuan
goals=[("Terpusat","Menyajikan informasi kunjungan & pendapatan dalam satu dasbor",TEAL),
       ("Memahami Pola","Membantu stakeholder membaca tren & pola kunjungan wisata",GOLD),
       ("Keputusan Berbasis Data","Mendukung keputusan operasional, promosi & anggaran — didukung prediksi",CORAL)]
gy=2.15
for t,d,col in goals:
    infocard(s,7.05,gy,5.55,1.3,t,d,accent=col,tsize=13.5,bsize=11)
    gy+=1.55
footer(s,4)

# =======================================================================
# SLIDE 5 — ANALYSIS: Isu & Permasalahan (3 kartu)
# =======================================================================
s=slide()
header(s,"Analysis","Tiga Akar Permasalahan",TEAL)
issues=[("01","Pengelolaan Data Buruk",
         "Data tersebar di file/sistem berbeda, format tak seragam, sering duplikasi → rawan salah & lambat.",TEAL),
        ("02","Pemanfaatan Belum Optimal",
         "Data hanya untuk laporan bulanan; tren musiman, jam puncak & segmen belum tergali.",GOLD),
        ("03","Keputusan Kurang Efektif",
         "Penjadwalan, promosi & anggaran masih berbasis perkiraan → layanan & biaya tidak optimal.",CORAL)]
w=3.9; gx=0.28; x0=0.72; y=2.35; h=3.6
for i,(num,t,d,col) in enumerate(issues):
    x=x0+i*(w+gx)
    card=rect(s,x,y,w,h,fill=CARD,rad=0.06,shadow=True)
    rect(s,x,y,w,0.12,fill=col,shape=MSO_SHAPE.RECTANGLE)
    tb=box(s,x+0.28,y+0.4,w-0.5,1.0)
    txt(tb.text_frame,num,size=40,color=col,bold=True,first=True)
    tb=box(s,x+0.28,y+1.5,w-0.55,h-1.7); tf=tb.text_frame; tf.word_wrap=True
    txt(tf,t,size=16,color=NAVY,bold=True,first=True,space_after=8,line=1.05)
    txt(tf,d,size=12,color=INK,line=1.22)
footer(s,5)

# =======================================================================
# SLIDE 6 — ANALYSIS: Stakeholder (S1/S2/S3)
# =======================================================================
s=slide()
header(s,"Analysis","Tiga Stakeholder Pengambil Keputusan",TEAL)
sh=[("S1","Kepala Operasional","Mengatur layanan, petugas & kesiapan fasilitas harian",
     "Butuh info kunjungan & kepadatan",TEAL),
    ("S2","Manajer Pemasaran","Menyusun kampanye promosi, kerja sama event & strategi",
     "Butuh tren kunjungan & efektivitas promosi",GOLD),
    ("S3","Manajer Keuangan","Memantau pendapatan, biaya operasional & alokasi anggaran",
     "Butuh info pendapatan, biaya & prioritas",CORAL)]
w=3.9; gx=0.28; x0=0.72; y=2.3; h=3.9
for i,(code,role,resp,need,col) in enumerate(sh):
    x=x0+i*(w+gx)
    card=rect(s,x,y,w,h,fill=CARD,rad=0.06,shadow=True)
    badge=rect(s,x+0.28,y+0.3,1.0,1.0,fill=col,shape=MSO_SHAPE.OVAL,shadow=True)
    tfc=badge.text_frame; tfc.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tfc,code,size=24,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
    tb=box(s,x+0.28,y+1.5,w-0.55,h-1.7); tf=tb.text_frame; tf.word_wrap=True
    txt(tf,role,size=16,color=NAVY,bold=True,first=True,space_after=8,line=1.05)
    txt(tf,"Tanggung jawab",size=9.5,color=col,bold=True,space_after=1)
    txt(tf,resp,size=11.5,color=INK,line=1.18,space_after=8)
    txt(tf,"Kepentingan di proyek BI",size=9.5,color=col,bold=True,space_after=1)
    txt(tf,need,size=11.5,color=INK,line=1.18)
footer(s,6)

# =======================================================================
# SLIDE 7 — ANALYSIS: Keputusan -> Kebutuhan Informasi
# =======================================================================
s=slide()
header(s,"Analysis","Dari Keputusan ke Kebutuhan Informasi",TEAL)
rows=[("S1","K1.1 · Berapa pengunjung minggu depan?","I1.1 · Prakiraan kunjungan 7 hari",TEAL),
      ("S1","K1.2 · Berapa petugas & fasilitas disiapkan?","I1.2 · Tren jam puncak & kepadatan",TEAL),
      ("S2","K2.1 · Kanal promosi mana paling efektif?","I2.1 · Performa & kontribusi tiap kanal",GOLD),
      ("S2","K2.2 · Promosi/paket apa diprioritaskan?","I2.2 · Segmentasi pengunjung",GOLD),
      ("S3","K3.1 · Berapa proyeksi pendapatan?","I3.1 · Pendapatan historis & proyeksi",CORAL),
      ("S3","K3.2 · Bagaimana alokasi anggaran tepat?","I3.2 · Biaya vs anggaran & statusnya",CORAL)]
y=2.15; h=0.72; gap=0.12
for code,dec,info,col in rows:
    rect(s,0.72,y,1.0,h,fill=col,rad=0.12)
    tb=box(s,0.72,y,1.0,h); tfc=tb.text_frame; tfc.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tfc,code,size=15,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
    d=rect(s,1.9,y,5.55,h,fill=CARD,rad=0.1)
    tf=d.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=True
    tf.margin_left=Inches(0.18)
    txt(tf,dec,size=12,color=INK,bold=True,first=True,line=1.0)
    arr=rect(s,7.55,y+h/2-0.14,0.4,0.28,fill=GOLD,shape=MSO_SHAPE.CHEVRON)
    inf=rect(s,8.1,y,4.5,h,fill=PALE,rad=0.1,lc=col,lw=1.0)
    tf=inf.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=True
    tf.margin_left=Inches(0.18)
    txt(tf,info,size=12,color=NAVY,bold=True,first=True,line=1.0)
    y+=h+gap
footer(s,7)
print("slides 4-7 OK")

# =======================================================================
# SLIDE 8 — DESIGN: Matriks metode data mining
# =======================================================================
s=slide()
header(s,"Design","Matriks: Informasi → Metode → Output",GOLD)
hdr=["Info","Metode","Teknik","Output di Dasbor"]
data=[("I1.1","Forecasting","Holt-Winters","Prediksi kunjungan 7 hari",TEAL),
      ("I1.2","Clustering","K-Means","Heatmap & klaster jam padat",TEAL),
      ("I2.1","Estimation","Regresi","Bar performa kanal promosi",GOLD),
      ("I2.2","Clustering","K-Means","Scatter segmen pengunjung",GOLD),
      ("I3.1","Forecasting","Holt-Winters","Line proyeksi pendapatan",CORAL),
      ("I3.2","Estimation","Variance Analysis","Combo biaya vs anggaran",CORAL)]
xs=[0.72,2.1,4.0,6.0]; ws=[1.3,1.8,1.9,6.55]; y=2.2; rh=0.66
# header row
for x,w,t in zip(xs,ws,hdr):
    rect(s,x,y,w-0.1,0.55,fill=NAVY,rad=0.08)
    tb=box(s,x,y,w-0.1,0.55); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    tf.margin_left=Inches(0.14)
    txt(tf,t,size=12,color=WHITE,bold=True,first=True)
y+=0.68
for code,met,tek,out,col in data:
    vals=[code,met,tek,out]
    for j,(x,w,v) in enumerate(zip(xs,ws,vals)):
        fill=CARD
        rect(s,x,y,w-0.1,rh,fill=fill,rad=0.06)
        if j==0: rect(s,x,y,0.08,rh,fill=col,shape=MSO_SHAPE.RECTANGLE)
        tb=box(s,x,y,w-0.1,rh); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
        tf.margin_left=Inches(0.14); tf.word_wrap=True
        txt(tf,v,size=11.5,color=(NAVY if j==0 else INK),bold=(j==0),first=True,line=1.0)
    y+=rh+0.08
footer(s,8)

# =======================================================================
# SLIDE 9 — DESIGN: Arsitektur data (star schema) + Python
# =======================================================================
s=slide()
header(s,"Design","Arsitektur Data & Integrasi Python",GOLD)
# star schema sederhana
cx,cy=3.2,4.2
center=rect(s,cx-0.95,cy-0.55,1.9,1.1,fill=NAVY,rad=0.12,shadow=True)
tf=center.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
txt(tf,"Dim_Tanggal",size=12,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
facts=[("Fact_Kunjungan",-2.1,-1.7,TEAL),("Fact_Pendapatan",2.1,-1.7,CORAL),
       ("Fact_Biaya",2.1,1.7,GOLD),("Fact_Promosi",-2.1,1.7,ORANGE)]
for nm,dx,dy,col in facts:
    fx,fy=cx+dx,cy+dy
    ln=s.shapes.add_connector(2,Inches(cx),Inches(cy),Inches(fx),Inches(fy))
    ln.line.color.rgb=LINE; ln.line.width=Pt(1.6)
    f=rect(s,fx-0.9,fy-0.42,1.8,0.84,fill=col,rad=0.12,shadow=True)
    tff=f.text_frame; tff.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tff,nm,size=11,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
tb=box(s,0.72,6.25,6,0.5)
txt(tb.text_frame,"Skema bintang (star schema) — semua fakta berelasi ke dimensi waktu",
    size=10.5,color=GREY,italic=True,first=True)
# panel kanan: python & pendekatan hibrida
infocard(s,7.0,2.15,5.6,2.0,"Pendekatan Data Hibrida",
    ["• Anchor RIIL: kunjungan wisata Yogyakarta 2022–2024 (Open Data Jogja / BPS DIY)",
     "• Data granular SINTETIK terkalibrasi: total & pola musiman konsisten dengan angka resmi"],
    accent=TEAL,tsize=14,bsize=11)
infocard(s,7.0,4.3,5.6,2.25,"Integrasi Python di Power BI",
    ["• pandas — ETL & pembentukan tabel granular",
     "• statsmodels — Holt-Winters (forecasting)",
     "• scikit-learn — K-Means & Regresi",
     "• matplotlib — visual model di dasbor"],
    accent=GOLD,tsize=14,bsize=11)
footer(s,9)

# =======================================================================
# SLIDE 10 — DESIGN: 4 menu dasbor
# =======================================================================
s=slide()
header(s,"Design","Empat Menu Dasbor per Stakeholder",GOLD)
menus=[("Overview","Manajemen","KPI lintas fungsi: kunjungan, pendapatan, anggaran, kanal teratas",NAVY),
       ("Operasional","S1","Prediksi 7 hari (I1.1) + heatmap kepadatan jam (I1.2)",TEAL),
       ("Pemasaran","S2","Efektivitas kanal (I2.1) + segmentasi pengunjung (I2.2)",GOLD),
       ("Keuangan","S3","Proyeksi pendapatan (I3.1) + variance anggaran (I3.2)",CORAL)]
w=2.95; gx=0.16; x0=0.72; y=2.4; h=3.4
for i,(t,who,d,col) in enumerate(menus):
    x=x0+i*(w+gx)
    card=rect(s,x,y,w,h,fill=CARD,rad=0.06,shadow=True)
    top=rect(s,x,y,w,0.95,fill=col,shape=MSO_SHAPE.ROUNDED_RECTANGLE,rad=0.06)
    rect(s,x,y+0.5,w,0.45,fill=col,shape=MSO_SHAPE.RECTANGLE)
    tb=box(s,x+0.1,y+0.12,w-0.2,0.8); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tf,f"PAGE {i+1}",size=10,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True,space_after=1)
    txt(tf,t,size=17,color=WHITE,bold=True,align=PP_ALIGN.CENTER)
    tb=box(s,x+0.2,y+1.15,w-0.4,h-1.3); tf=tb.text_frame; tf.word_wrap=True
    pill=rect(s,x+w/2-0.55,y+1.2,1.1,0.4,fill=PALE,rad=0.5,lc=col,lw=1)
    tfp=pill.text_frame; tfp.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tfp,who,size=11,color=col,bold=True,align=PP_ALIGN.CENTER,first=True)
    tb=box(s,x+0.24,y+1.85,w-0.45,h-2.0); tf=tb.text_frame; tf.word_wrap=True
    txt(tf,d,size=11.5,color=INK,align=PP_ALIGN.CENTER,line=1.25,first=True)
footer(s,10)
print("slides 8-10 OK")

# section divider Develop
def divider(kicker,title,sub,col,n):
    s=slide()
    rect(s,0,0,13.333,7.5,fill=NAVY,shape=MSO_SHAPE.RECTANGLE)
    rect(s,0,3.05,13.333,1.6,fill=col,shape=MSO_SHAPE.RECTANGLE)
    tb=box(s,0.9,3.2,11.5,0.6)
    txt(tb.text_frame,kicker.upper(),size=15,color=WHITE,bold=True,first=True)
    tb=box(s,0.85,3.6,11.6,1.0)
    txt(tb.text_frame,title,size=34,color=WHITE,bold=True,first=True)
    tb=box(s,0.9,4.8,11.4,0.8)
    txt(tb.text_frame,sub,size=14,color=RGBColor(0xC7,0xD6,0xD2),first=True,line=1.15)
    footer(s,n)
    return s

divider("Fase 3 · Develop","Prediksi & Data Mining di Dalam Dasbor",
        "Jawaban catatan dosen: setiap model prediksi & data mining ditanam ke dasbor dan menautkan hasil langsung ke keputusan stakeholder (K1.1–K3.2).",
        TEAL,11)

# =======================================================================
# SLIDE 12 — DEVELOP: I1.1 Prediksi kunjungan 7 hari
# =======================================================================
s=slide()
header(s,"Develop · S1","Prediksi Kunjungan 7 Hari  (I1.1)",TEAL)
chart(s,f"{CH}/i11_forecast_harian.png",0.6,2.05,7.7)
kpi(s,8.6,2.15,2.0,1.15,f"{R['I1.1']['mape']}%","MAPE (akurasi backtest)",TEAL)
kpi(s,10.75,2.15,1.95,1.15,f"{R['I1.1']['rata2_ramalan']//1000}rb","Rata-rata/hari (7 hari)",GOLD)
infocard(s,8.6,3.55,4.1,1.7,"Metode & Temuan",
    ["Holt-Winters (Exponential Smoothing, musiman mingguan).",
     f"Puncak diprediksi {R['I1.1']['puncak']}; akhir pekan konsisten ramai."],
    accent=TEAL,tsize=12.5,bsize=11)
decision_panel(s,8.6,5.4,4.1,1.35,"K1.1",
    "Jadwalkan kapasitas & stok layanan sesuai prediksi — siapkan lonjakan akhir pekan lebih awal.")
footer(s,12)

# =======================================================================
# SLIDE 13 — DEVELOP: I1.2 Kepadatan jam (K-Means)
# =======================================================================
s=slide()
header(s,"Develop · S1","Klaster Jam Padat  (I1.2)",TEAL)
chart(s,f"{CH}/i12_heatmap_jam.png",0.55,2.0,4.9)
infocard(s,5.85,2.05,6.75,1.85,"K-Means: 3 Klaster Kepadatan Jam",
    [f"Jam PADAT: {R['I1.2']['jam_padat'][0]}–{R['I1.2']['jam_padat'][-1]} (≈{R['I1.2']['rata2_padat']:,} pengunjung/jam).",
     f"Jam SEPI hanya ≈{R['I1.2']['rata2_sepi']:,}/jam. Sabtu–Minggu jauh lebih padat dari hari kerja."],
    accent=TEAL,tsize=14,bsize=12)
# tiga pill klaster
for i,(nm,col) in enumerate([("Sepi",GOLD),("Sedang",ORANGE),("Padat",CORAL)]):
    p=rect(s,5.85+i*1.35,4.05,1.2,0.5,fill=col,rad=0.4)
    tf=p.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tf,nm,size=12,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
decision_panel(s,5.85,4.85,6.75,1.9,"K1.2",
    R['I1.2']['rekomendasi']+". Loket ekstra & rotasi shift difokuskan pada blok jam padat.")
footer(s,13)

# =======================================================================
# SLIDE 14 — DEVELOP: I2.1 + I2.2 Pemasaran
# =======================================================================
s=slide()
header(s,"Develop · S2","Efektivitas Kanal & Segmentasi  (I2.1 · I2.2)",GOLD)
chart_h(s,f"{CH}/i21_regresi_kanal.png",0.55,2.1,2.15)
chart_h(s,f"{CH}/i22_segmentasi.png",0.55,4.45,2.35)
infocard(s,6.9,2.05,5.7,1.55,"I2.1 · Regresi Efektivitas Kanal",
    [f"Kanal terefektif: {R['I2.1']['kanal_terbaik']} ({R['I2.1']['koef_per_juta'][R['I2.1']['kanal_terbaik']]:.0f} pengunjung/juta Rp); terlemah: {R['I2.1']['kanal_terlemah']} (R²={R['I2.1']['r2']})."],
    accent=GOLD,tsize=13,bsize=11.5)
infocard(s,6.9,3.75,5.7,1.55,"I2.2 · Segmentasi K-Means (4 Persona)",
    [" · ".join(sg['persona'] for sg in R['I2.2']['segmen'][:2]),
     " · ".join(sg['persona'] for sg in R['I2.2']['segmen'][2:])],
    accent=ORANGE,tsize=13,bsize=11.5)
decision_panel(s,6.9,5.45,5.7,1.3,"K2.1 · K2.2",
    f"Geser anggaran promosi ke {R['I2.1']['kanal_terbaik']}; rancang paket per persona dominan.")
footer(s,14)

# =======================================================================
# SLIDE 15 — DEVELOP: I3.1 + I3.2 Keuangan
# =======================================================================
s=slide()
header(s,"Develop · S3","Proyeksi Pendapatan & Anggaran  (I3.1 · I3.2)",CORAL)
chart_h(s,f"{CH}/i31_forecast_pendapatan.png",0.55,2.1,2.15)
chart_h(s,f"{CH}/i32_variance.png",0.6,4.45,2.35)
kpi(s,7.1,2.1,5.5,1.15,rp(R['I3.1']['proyeksi_bln_depan']),
    f"Proyeksi pendapatan bulan depan  ·  MAPE {R['I3.1']['mape']}%",CORAL)
vd=R['I3.2']['detail']
infocard(s,7.1,3.5,5.5,1.85,"I3.2 · Variance Anggaran vs Realisasi",
    [f"{d['kategori']}: {d['var']:+.1f}%  →  {d['status']}" for d in vd],
    accent=GOLD,tsize=13,bsize=11.5)
decision_panel(s,7.1,5.55,5.5,1.2,"K3.1 · K3.2",
    "Tetapkan target realistis dari proyeksi; realokasikan pos 'Hemat' ke prioritas perawatan.")
footer(s,15)
print("slides 11-15 OK")

# =======================================================================
# SLIDE 16 — IMPLEMENT: dari dasbor ke keputusan
# =======================================================================
s=slide()
header(s,"Implement","Setiap Menu Mendukung Keputusan yang Jelas",CORAL)
rows=[("Overview","Manajemen","Pantau KPI kunjungan, pendapatan & anggaran dalam satu layar",NAVY),
      ("Operasional","S1","Baca prediksi & heatmap → tentukan jumlah petugas (K1.1, K1.2)",TEAL),
      ("Pemasaran","S2","Baca efektivitas kanal & segmen → arahkan promosi (K2.1, K2.2)",GOLD),
      ("Keuangan","S3","Baca proyeksi & variance → target & alokasi anggaran (K3.1, K3.2)",CORAL)]
y=2.25; h=0.95; gap=0.14
for menu,who,act,col in rows:
    rect(s,0.72,y,2.7,h,fill=col,rad=0.08,shadow=True)
    tb=box(s,0.72,y,2.7,h); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    txt(tf,menu,size=15,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True,space_after=1)
    txt(tf,who,size=10.5,color=WHITE,align=PP_ALIGN.CENTER)
    arr=rect(s,3.5,y+h/2-0.15,0.45,0.3,fill=GOLD,shape=MSO_SHAPE.CHEVRON)
    d=rect(s,4.1,y,8.5,h,fill=CARD,rad=0.06)
    rect(s,4.1,y,0.08,h,fill=col,shape=MSO_SHAPE.RECTANGLE)
    tf=d.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=True
    tf.margin_left=Inches(0.25)
    txt(tf,act,size=13.5,color=INK,first=True,line=1.1)
    y+=h+gap
footer(s,16)

# =======================================================================
# SLIDE 17 — EVALUATION: sebelum vs sesudah
# =======================================================================
s=slide()
header(s,"Evaluation","Dampak: Sebelum vs Sesudah BI",NAVY)
# dua kolom header
rect(s,0.72,2.1,5.9,0.6,fill=GREY,rad=0.08)
tb=box(s,0.72,2.1,5.9,0.6); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
txt(tf,"SEBELUM  —  berbasis perkiraan",size=13,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
rect(s,6.72,2.1,5.9,0.6,fill=TEAL,rad=0.08)
tb=box(s,6.72,2.1,5.9,0.6); tf=tb.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE
txt(tf,"SESUDAH  —  berbasis prediksi & data",size=13,color=WHITE,bold=True,align=PP_ALIGN.CENTER,first=True)
pairs=[("Estimasi kunjungan mengandalkan insting","Prediksi kuantitatif 7 hari (MAPE "+f"{R['I1.1']['mape']}%)"),
       ("Petugas seragam tiap hari","Ditambah tepat pada jam & hari padat"),
       ("Anggaran promosi dibagi rata","Diarahkan ke kanal terefektif ("+R['I2.1']['kanal_terbaik']+")"),
       ("Target pendapatan berbasis rata-rata kasar","Proyeksi berbasis tren & musiman"),
       ("Alokasi anggaran statis","Realokasi berdasar variance (hemat/over)")]
y=2.9; h=0.72; gap=0.1
for a,b in pairs:
    d=rect(s,0.72,y,5.9,h,fill=CARD,rad=0.06)
    tf=d.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=True; tf.margin_left=Inches(0.2)
    txt(tf,a,size=11.5,color=GREY,first=True,line=1.0)
    d=rect(s,6.72,y,5.9,h,fill=PALE,rad=0.06,lc=TEAL,lw=1)
    tf=d.text_frame; tf.vertical_anchor=MSO_ANCHOR.MIDDLE; tf.word_wrap=True; tf.margin_left=Inches(0.2)
    txt(tf,b,size=11.5,color=NAVY,bold=True,first=True,line=1.0)
    y+=h+gap
footer(s,17)

# =======================================================================
# SLIDE 18 — KESIMPULAN
# =======================================================================
s=slide()
header(s,"Kesimpulan","Ringkasan & Nilai Proyek",NAVY)
kpis=[(f"{R['OVERVIEW']['pertumbuhan_yoy_pengunjung']:.0f}%","Pertumbuhan kunjungan 2024 (YoY)",TEAL),
      (f"{R['I1.1']['mape']}%","Akurasi prediksi kunjungan (MAPE)",GOLD),
      ("6","Kebutuhan informasi terpenuhi (I1.1–I3.2)",ORANGE),
      ("4","Dasbor keputusan per stakeholder",CORAL)]
w=2.95; gx=0.16; x0=0.72; y=2.25
for i,(v,l,col) in enumerate(kpis):
    kpi(s,x0+i*(w+gx),y,w,1.5,v,l,col)
infocard(s,0.72,4.15,11.9,2.35,"Poin Kunci",
    ["• Prediksi & data mining (Forecasting, Clustering, Estimation) TERINTEGRASI langsung ke dalam dasbor — bukan analisis terpisah.",
     "• Setiap menu dasbor menjawab keputusan spesifik stakeholder (K1.1–K3.2), sehingga keputusan menjadi lebih cepat, tepat, dan berbasis data.",
     "• Pendekatan data hibrida menjaga hasil tetap realistis: angka anchor resmi 2022–2024 + data granular sintetik terkalibrasi.",
     "• Pengembangan lanjut: integrasi data riil (POS/gate/CRM), model klasifikasi & association, serta auto-refresh model."],
    accent=NAVY,tsize=15,bsize=12.5)
footer(s,18)

# =======================================================================
# SLIDE 19 — THANK YOU (perbaikan slide penutup)
# =======================================================================
s=slide()
rect(s,0,0,13.333,7.5,fill=NAVY,shape=MSO_SHAPE.RECTANGLE)
rect(s,0,0,13.333,0.5,fill=TEAL,shape=MSO_SHAPE.RECTANGLE)
rect(s,0,7.0,13.333,0.5,fill=GOLD,shape=MSO_SHAPE.RECTANGLE)
for i,(cx,col) in enumerate([(11.0,TEAL),(11.7,GOLD),(12.4,CORAL)]):
    rect(s,cx,0.95,0.5,0.5,fill=col,shape=MSO_SHAPE.OVAL)
tb=box(s,0.9,2.5,11.5,1.4)
txt(tb.text_frame,"Terima Kasih",size=52,color=WHITE,bold=True,first=True)
tb=box(s,0.95,4.0,11.5,0.7)
txt(tb.text_frame,"Diskusi & masukan sangat kami harapkan untuk penyempurnaan proyek.",
    size=16,color=RGBColor(0xC7,0xD6,0xD2),first=True)
tb=box(s,0.95,5.2,11.5,1.0); tf=tb.text_frame
txt(tf,"Kelompok 1  ·  Business Intelligence",size=15,color=GOLD,bold=True,first=True,space_after=3)
txt(tf,"Program Studi Informatika — Universitas Islam Indonesia  ·  2026",size=13,color=WHITE)

out=f"{BASE}/Business_Intelligence_Kelompok1_REVISI.pptx"
prs.save(out)
print("slides 16-19 OK")
print("SAVED:",out,"| total slides:",len(prs.slides._sldIdLst))
