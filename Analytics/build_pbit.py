# -*- coding: utf-8 -*-
"""Bangun template Power BI (.pbit) untuk proyek BI Pariwisata Yogyakarta.
Berisi model tabular (star schema + measure DAX) yang memuat CSV di PowerBI/data,
dan laporan 4 halaman (Overview, Operasional, Pemasaran, Keuangan).
Buka .pbit di Power BI Desktop -> data dimuat -> File > Save As -> .pbix."""
import json, os, uuid, zipfile

BASE=r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
DATA_WIN=r"D:\Project\Machine_Learning\Analisis_bisnis_pariwisata_BI\PowerBI\data"
OUT_PBIT=f"{BASE}/PowerBI/BI_Pariwisata_Yogyakarta.pbit"
REF_THEME=(r"C:/Users/LENOVO/AppData/Local/Temp/claude/"
           r"D--Project-Machine-Learning-Analisis-bisnis-pariwisata-BI/"
           r"d3815f8f-6d9e-488d-b017-d5d30791adae/scratchpad/pbix_ref/"
           r"Report/StaticResources/SharedResources/BaseThemes/CY26SU04.json")

def gid(): return uuid.uuid4().hex[:20]

# =====================================================================
# 1) MODEL (TMSL DataModelSchema)
# =====================================================================
def mpart(csv, coltypes):
    """M partition: baca CSV -> promote header -> set tipe."""
    tc=", ".join('{"%s", %s}'%(c,t) for c,t in coltypes)
    return ["let",
        f'    Source = Csv.Document(File.Contents("{DATA_WIN}\\{csv}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Head = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f"    Typed = Table.TransformColumnTypes(Head, {{{tc}}})",
        "in", "    Typed"]

def col(name, dt, fmt=None, summ="none", hidden=False, sortby=None):
    c={"name":name,"dataType":dt,"sourceColumn":name,"summarizeBy":summ}
    if fmt: c["formatString"]=fmt
    if hidden: c["isHidden"]=True
    if sortby: c["sortByColumn"]=sortby
    return c

# M type tokens
DT="type datetime"; I="Int64.Type"; N="type number"; T="type text"

def table(name, cols, csv, coltypes, measures=None, datecat=False):
    t={"name":name,"columns":cols,
       "partitions":[{"name":name,"mode":"import",
                      "source":{"type":"m","expression":mpart(csv,coltypes)}}]}
    if measures: t["measures"]=measures
    if datecat: t["dataCategory"]="Time"
    return t

def M(name, expr, fmt=None):
    m={"name":name,"expression":expr}
    if fmt: m["formatString"]=fmt
    return m

RP='"Rp" #,##0'; NUM="#,##0"; PCT="0.0%"; DEC="#,##0.0"

# ---- Dim_Tanggal ----
dim_cols=[col("Tanggal","dateTime","General Date"),col("Tahun","int64"),
  col("BulanNo","int64"),col("NamaBulan","string"),col("Kuartal","string"),
  col("NamaHari","string"),col("JenisHari","string"),col("TahunBulan","string"),
  col("AwalBulan","dateTime","General Date")]
dim_ct=[("Tanggal",DT),("Tahun",I),("BulanNo",I),("NamaBulan",T),("Kuartal",T),
  ("NamaHari",T),("JenisHari",T),("TahunBulan",T),("AwalBulan",DT)]

# ---- Fact_Bulanan (+ semua measure) ----
fb_cols=[col("Tanggal","dateTime","General Date"),col("Tahun","int64"),col("Bulan","string"),
  col("BulanNo","int64"),col("TahunBulan","string"),col("TotalPengunjung","int64",NUM,"sum"),
  col("PendapatanTiket","int64",RP,"sum"),col("PendapatanParkir","int64",RP,"sum"),
  col("PendapatanTenant","int64",RP,"sum"),col("TotalPendapatan","int64",RP,"sum"),
  col("BiayaOperasional","int64",RP,"sum"),col("BiayaPromosi","int64",RP,"sum"),
  col("BiayaPerawatan","int64",RP,"sum"),col("TotalBiaya","int64",RP,"sum"),
  col("Profit","int64",RP,"sum")]
fb_ct=[("Tanggal",DT),("Tahun",I),("Bulan",T),("BulanNo",I),("TahunBulan",T),
  ("TotalPengunjung",I),("PendapatanTiket",I),("PendapatanParkir",I),("PendapatanTenant",I),
  ("TotalPendapatan",I),("BiayaOperasional",I),("BiayaPromosi",I),("BiayaPerawatan",I),
  ("TotalBiaya",I),("Profit",I)]
measures=[
  M("Total Pengunjung","SUM(Fact_Bulanan[TotalPengunjung])",NUM),
  M("Total Pendapatan","SUM(Fact_Bulanan[TotalPendapatan])",RP),
  M("Total Biaya","SUM(Fact_Bulanan[TotalBiaya])",RP),
  M("Total Profit","[Total Pendapatan] - [Total Biaya]",RP),
  M("Margin Profit %","DIVIDE([Total Profit], [Total Pendapatan])",PCT),
  M("Rata-rata Pengunjung Harian","AVERAGE(Fact_Kunjungan_Harian[Pengunjung])",NUM),
  M("YoY Pengunjung %",
    # tahun terakhir yang PUNYA data (Fact_Bulanan) -> hindari 2025 kosong dari kalender;
    # bandingkan tahun tsb vs tahun sebelumnya, tidak tergantung slicer aktif
    "VAR yr = MAX(Fact_Bulanan[Tahun]) "
    "VAR cy = CALCULATE([Total Pengunjung], ALL(Dim_Tanggal), Fact_Bulanan[Tahun] = yr) "
    "VAR py = CALCULATE([Total Pengunjung], ALL(Dim_Tanggal), Fact_Bulanan[Tahun] = yr - 1) "
    "RETURN DIVIDE(cy - py, py)",PCT),
  M("Kunjungan Aktual","SUM(Kunjungan_TimeSeries[Aktual])",NUM),
  M("Kunjungan Prediksi","SUM(Kunjungan_TimeSeries[Prediksi])",NUM),
  M("Pendapatan Aktual","SUM(Pendapatan_TimeSeries[Aktual])",RP),
  M("Pendapatan Proyeksi","SUM(Pendapatan_TimeSeries[Proyeksi])",RP),
  M("Kepadatan per Jam","SUM(Fact_KepadatanJam[Pengunjung])",NUM),
  M("Total Estimasi Kunjungan","SUM(Fact_Promosi[EstimasiPengunjung])",NUM),
  M("Efektivitas Kanal per Juta","AVERAGE(Fact_Promosi[EfektivitasPerJuta])",DEC),
  M("Total Biaya Promosi","SUM(Fact_Promosi[BiayaPromosi])",RP),
  M("Jumlah Sampel Pengunjung","COUNTROWS(Fact_Segmen)",NUM),
  M("Rata-rata Usia","AVERAGE(Fact_Segmen[Usia])",NUM),
  M("Rata-rata Pengeluaran","AVERAGE(Fact_Segmen[Pengeluaran])",RP),
  M("Total Anggaran Operasional","SUM(Anggaran[AnggaranOperasional])",RP),
  M("Realisasi Operasional","SUM(Fact_Bulanan[BiayaOperasional])",RP),
  # --- KPI Overview tambahan (sesuai dokumen) ---
  M("Total Anggaran",
    "SUM(Anggaran[AnggaranOperasional]) + SUM(Anggaran[AnggaranPromosi]) "
    "+ SUM(Anggaran[AnggaranPerawatan])",RP),
  M("Varians Anggaran %","DIVIDE([Total Biaya] - [Total Anggaran], [Total Anggaran])",PCT),
  M("Kanal Teratas",
    "VAR r = TOPN(1, VALUES(Fact_Promosi[Kanal]), [Efektivitas Kanal per Juta], DESC) "
    "RETURN CONCATENATEX(r, Fact_Promosi[Kanal])"),
  # --- untuk scatter segmen representatif ---
  M("Rata Usia (Segmen)","AVERAGE(Segmen_Representatif[RataUsia])",DEC),
  M("Rata Pengeluaran (Segmen)","AVERAGE(Segmen_Representatif[RataPengeluaran])",RP),
  M("Jumlah Diwakili","SUM(Segmen_Representatif[Jumlah])",NUM),
]

tables=[
 table("Dim_Tanggal",dim_cols,"Dim_Tanggal.csv",dim_ct,datecat=True),
 table("Fact_Bulanan",fb_cols,"Fact_Bulanan.csv",fb_ct,measures=measures),
 table("Fact_Kunjungan_Harian",
   [col("Tanggal","dateTime","General Date"),col("Pengunjung","int64",NUM,"sum")],
   "Fact_Kunjungan_Harian.csv",[("Tanggal",DT),("Pengunjung",I)]),
 table("Kunjungan_TimeSeries",
   [col("Tanggal","dateTime","General Date"),col("Aktual","double",NUM,"sum"),
    col("Prediksi","double",NUM,"sum")],
   "Kunjungan_TimeSeries.csv",[("Tanggal",DT),("Aktual",N),("Prediksi",N)]),
 table("Pendapatan_TimeSeries",
   [col("Tanggal","dateTime","General Date"),col("Aktual","double",RP,"sum"),
    col("Proyeksi","double",RP,"sum")],
   "Pendapatan_TimeSeries.csv",[("Tanggal",DT),("Aktual",N),("Proyeksi",N)]),
 table("Fact_Promosi",
   [col("Tanggal","dateTime","General Date"),col("Tahun","int64"),col("Bulan","string"),
    col("Kanal","string"),col("BiayaPromosi","int64",RP,"sum"),
    col("EstimasiPengunjung","int64",NUM,"sum"),col("EfektivitasPerJuta","double",DEC,"average")],
   "Fact_Promosi.csv",[("Tanggal",DT),("Tahun",I),("Bulan",T),("Kanal",T),
    ("BiayaPromosi",I),("EstimasiPengunjung",I),("EfektivitasPerJuta",N)]),
 table("Fact_Segmen",
   [col("ID","int64",NUM,"none"),col("Asal","string"),col("Usia","int64",NUM,"average"),
    col("Pengeluaran","int64",RP,"average"),col("LamaKunjunganJam","double",DEC,"average"),
    col("Rombongan","int64",NUM,"average"),col("Persona","string")],
   "Fact_Segmen.csv",[("ID",I),("Asal",T),("Usia",I),("Pengeluaran",I),("LamaKunjunganJam",N),
    ("Rombongan",I),("Persona",T)]),
 table("Segmen_Representatif",
   [col("Titik","int64",NUM,"none"),col("Persona","string"),
    col("RataUsia","double",DEC,"average"),col("RataPengeluaran","double",RP,"average"),
    col("Jumlah","int64",NUM,"sum"),col("RataRombongan","double",DEC,"average")],
   "Segmen_Representatif.csv",[("Titik",I),("Persona",T),("RataUsia",N),
    ("RataPengeluaran",N),("Jumlah",I),("RataRombongan",N)]),
 table("Fact_KepadatanJam",
   [col("Jam","string"),col("Klaster","string"),col("Hari","string",sortby="HariNo"),
    col("Pengunjung","int64",NUM,"sum"),col("HariNo","int64")],
   "Fact_KepadatanJam.csv",[("Jam",T),("Klaster",T),("Hari",T),("Pengunjung",I),("HariNo",I)]),
 table("Anggaran",
   [col("Tanggal","dateTime","General Date"),col("Tahun","int64"),col("Bulan","string"),
    col("AnggaranOperasional","int64",RP,"sum"),col("AnggaranPromosi","int64",RP,"sum"),
    col("AnggaranPerawatan","int64",RP,"sum")],
   "Anggaran.csv",[("Tanggal",DT),("Tahun",I),("Bulan",T),
    ("AnggaranOperasional",I),("AnggaranPromosi",I),("AnggaranPerawatan",I)]),
]

def rel(ft,fc,tt,tc):
    # nama relationship DETERMINISTIK (bukan uuid acak) supaya rebuild tidak
    # dianggap "relationship berubah" -> tidak memaksa refresh manual tiap kali
    return {"name":f"rel_{ft}_{fc}__{tt}_{tc}","fromTable":ft,"fromColumn":fc,
            "toTable":tt,"toColumn":tc,"crossFilteringBehavior":"oneDirection"}
relationships=[
 rel("Fact_Bulanan","Tanggal","Dim_Tanggal","Tanggal"),
 rel("Fact_Kunjungan_Harian","Tanggal","Dim_Tanggal","Tanggal"),
 rel("Fact_Promosi","Tanggal","Dim_Tanggal","Tanggal"),
 rel("Anggaran","Tanggal","Dim_Tanggal","Tanggal"),
]

model={"name":"BI_Pariwisata_Yogyakarta","compatibilityLevel":1567,
 "model":{"culture":"id-ID","defaultPowerBIDataSourceVersion":"powerBI_V3",
   "sourceQueryCulture":"id-ID",
   "dataAccessOptions":{"legacyRedirects":True,"returnErrorValuesAsNull":True},
   "tables":tables,"relationships":relationships,
   "cultures":[{"name":"id-ID","linguisticMetadata":{"content":{"Version":"1.0.0","Language":"id-ID"},
     "contentType":"json"}}],
   "annotations":[{"name":"PBI_QueryOrder",
     "value":json.dumps([t["name"] for t in tables])},
    {"name":"__PBI_TimeIntelligenceEnabled","value":"0"}]}}
print("model tables:",len(tables),"| measures:",len(measures),"| relationships:",len(relationships))

# =====================================================================
# 2) LAPORAN (Layout legacy)
# =====================================================================
ALIAS="abcdefghijklmnop"
def field(entity, prop, measure=True):
    return {"entity":entity,"prop":prop,"measure":measure}

def proto(fields, order_cat=None, order_meas=None):
    ents=[];
    for f in fields:
        if f["entity"] not in ents: ents.append(f["entity"])
    amap={e:ALIAS[i] for i,e in enumerate(ents)}
    From=[{"Name":amap[e],"Entity":e,"Type":0} for e in ents]
    Select=[]
    for f in fields:
        kind="Measure" if f["measure"] else "Column"
        Select.append({kind:{"Expression":{"SourceRef":{"Source":amap[f["entity"]]}},
                             "Property":f["prop"]},
                       "Name":f'{f["entity"]}.{f["prop"]}',
                       "NativeReferenceName":f["prop"]})
    q={"Version":2,"From":From,"Select":Select}
    ob=[]
    if order_cat is not None:
        f=fields[order_cat]
        ob.append({"Direction":1,"Expression":{"Column":{"Expression":{"SourceRef":{"Source":amap[f["entity"]]}},"Property":f["prop"]}}})
    elif order_meas is not None:
        f=fields[order_meas]
        ob.append({"Direction":2,"Expression":{"Measure":{"Expression":{"SourceRef":{"Source":amap[f["entity"]]}},"Property":f["prop"]}}})
    if ob: q["OrderBy"]=ob
    return q

def qref(f): return f'{f["entity"]}.{f["prop"]}'

def visual(vtype, x,y,w,h, roles, tab, title=None, order_cat=None, order_meas=None, objects=None):
    """roles: dict role-> list of field dicts (urutan sesuai proto).
    objects: dict formatting visual (mis. conditional background utk heatmap matrix)."""
    flat=[];
    for r in roles.values(): flat+=r
    projections={}
    for role,fs in roles.items():
        arr=[]
        for i,f in enumerate(fs):
            e={"queryRef":qref(f)}
            if role in ("Category","Series") and i==0: e["active"]=True
            arr.append(e)
        projections[role]=arr
    sv={"visualType":vtype,"projections":projections,
        "prototypeQuery":proto(flat,order_cat,order_meas),
        "drillFilterOtherVisuals":True}
    vcobj={}
    if title is not None:
        vcobj["title"]=[{"properties":{"show":{"expr":{"Literal":{"Value":"true"}}},
          "text":{"expr":{"Literal":{"Value":"'%s'"%title}}},
          "fontColor":{"solid":{"color":{"expr":{"Literal":{"Value":"'#14343B'"}}}}},
          "fontSize":{"expr":{"Literal":{"Value":"11D"}}},
          "bold":{"expr":{"Literal":{"Value":"true"}}}}}]
    if vcobj: sv["vcObjects"]=vcobj
    cfg={"name":gid(),
     "layouts":[{"id":0,"position":{"x":x,"y":y,"z":tab,"width":w,"height":h,"tabOrder":tab}}],
     "singleVisual":sv}
    _specs.append({"vtype":vtype,"x":x,"y":y,"w":w,"h":h,"roles":roles,
                   "title":title,"oc":order_cat,"om":order_meas,"tab":tab,"objects":objects})
    return {"x":x,"y":y,"z":tab,"width":w,"height":h,
            "config":json.dumps(cfg,ensure_ascii=False),"filters":"[]","tabOrder":tab}

_specs=[]; PAGES=[]

# shortcut field makers
def me(entity,prop): return field(entity,prop,True)
def cocol(entity,prop): return field(entity,prop,False)

def section(display, visuals):
    PAGES.append({"display":display,"specs":_specs[-len(visuals):]})
    return {"id":0,"name":gid(),"displayName":display,"filters":"[]",
      "ordinal":None,"visualContainers":visuals,"config":"{}","displayOption":1,
      "width":1280,"height":720}

secs=[]
# ---------- Overview ----------
v=[]; t=1000
v.append(visual("cardVisual",16,16,190,96,{"Data":[me("Fact_Bulanan","Total Pengunjung")]},t,"Total Pengunjung")); t+=1000
v.append(visual("cardVisual",214,16,190,96,{"Data":[me("Fact_Bulanan","Total Pendapatan")]},t,"Total Pendapatan")); t+=1000
v.append(visual("cardVisual",412,16,190,96,{"Data":[me("Fact_Bulanan","Total Profit")]},t,"Profit")); t+=1000
v.append(visual("cardVisual",610,16,190,96,{"Data":[me("Fact_Bulanan","YoY Pengunjung %")]},t,"Pertumbuhan YoY")); t+=1000
v.append(visual("cardVisual",808,16,190,96,{"Data":[me("Fact_Bulanan","Varians Anggaran %")]},t,"Status Anggaran")); t+=1000
v.append(visual("cardVisual",1006,16,218,96,{"Data":[me("Fact_Bulanan","Kanal Teratas")]},t,"Kanal Promosi Teratas")); t+=1000
v.append(visual("slicer",16,124,320,80,{"Values":[cocol("Dim_Tanggal","Tahun")]},t,"Tahun")); t+=1000
v.append(visual("lineChart",16,214,760,240,
    {"Y":[me("Fact_Bulanan","Total Pendapatan")],"Category":[cocol("Fact_Bulanan","Tanggal")]},
    t,"Tren Pendapatan Bulanan",order_cat=1)); t+=1000
v.append(visual("clusteredColumnChart",790,214,434,240,
    {"Category":[cocol("Fact_Bulanan","Tahun")],"Y":[me("Fact_Bulanan","Total Pengunjung")]},
    t,"Total Pengunjung per Tahun")); t+=1000
v.append(visual("clusteredColumnChart",16,466,1208,236,
    {"Category":[cocol("Fact_Bulanan","Tanggal")],
     "Y":[me("Fact_Bulanan","Total Pendapatan"),me("Fact_Bulanan","Total Biaya")]},
    t,"Pendapatan vs Biaya Bulanan",order_cat=0));
secs.append(section("Overview",v))

# ---------- Operasional (S1) ----------
v=[]; t=1000
v.append(visual("cardVisual",16,16,296,96,{"Data":[me("Fact_Bulanan","Rata-rata Pengunjung Harian")]},t,"Rata-rata Pengunjung/Hari")); t+=1000
v.append(visual("cardVisual",320,16,296,96,{"Data":[me("Fact_Bulanan","Total Pengunjung")]},t,"Total Pengunjung")); t+=1000
v.append(visual("slicer",624,16,300,96,{"Values":[cocol("Dim_Tanggal","JenisHari")]},t,"Jenis Hari")); t+=1000
v.append(visual("lineChart",16,124,800,290,
    {"Y":[me("Fact_Bulanan","Kunjungan Aktual"),me("Fact_Bulanan","Kunjungan Prediksi")],
     "Category":[cocol("Kunjungan_TimeSeries","Tanggal")]},
    t,"Prediksi Kunjungan 7 Hari (I1.1)  -> Keputusan K1.1",order_cat=2)); t+=1000
# heatmap = matrix (pivotTable) dgn background gradasi -> warna makin pekat = makin padat
def _grad_bg(entity, measure, cmin, cmax):
    # referensikan MEASURE yg sudah diproyeksikan (bukan agregat kolom mentah)
    inp={"Measure":{"Expression":{"SourceRef":{"Entity":entity}},"Property":measure}}
    fill={"FillRule":{"Input":inp,"FillRule":{"linearGradient2":{
        "min":{"color":{"Literal":{"Value":f"'{cmin}'"}}},
        "max":{"color":{"Literal":{"Value":f"'{cmax}'"}}}}}}}
    return {"values":[{"properties":{"backColor":{"solid":{"color":{"expr":fill}}}}}]}
heat_bg=_grad_bg("Fact_Bulanan","Kepadatan per Jam","#EAF1F0","#E76F51")
v.append(visual("pivotTable",16,424,800,278,
    {"Rows":[cocol("Fact_KepadatanJam","Jam")],
     "Columns":[cocol("Fact_KepadatanJam","Hari")],
     "Values":[me("Fact_Bulanan","Kepadatan per Jam")]},
    t,"Heatmap Kepadatan Jam x Hari (I1.2)  -> Keputusan K1.2",objects=heat_bg)); t+=1000
v.append(visual("tableEx",830,124,394,578,
    {"Values":[cocol("Fact_KepadatanJam","Klaster"),me("Fact_Bulanan","Kepadatan per Jam")]},
    t,"Rata-rata Beban per Klaster Jam"));
secs.append(section("Operasional (S1)",v))

# ---------- Pemasaran (S2) ----------
v=[]; t=1000
v.append(visual("cardVisual",16,16,296,96,{"Data":[me("Fact_Bulanan","Total Estimasi Kunjungan")]},t,"Estimasi Kunjungan dari Promosi")); t+=1000
v.append(visual("cardVisual",320,16,296,96,{"Data":[me("Fact_Bulanan","Total Biaya Promosi")]},t,"Total Biaya Promosi")); t+=1000
v.append(visual("slicer",624,16,300,96,{"Values":[cocol("Fact_Promosi","Kanal")]},t,"Kanal")); t+=1000
v.append(visual("clusteredBarChart",16,124,620,280,
    {"Category":[cocol("Fact_Promosi","Kanal")],"Y":[me("Fact_Bulanan","Efektivitas Kanal per Juta")]},
    t,"Efektivitas Kanal /Juta Rp (I2.1)  -> K2.1",order_meas=1)); t+=1000
v.append(visual("clusteredColumnChart",650,124,574,280,
    {"Category":[cocol("Fact_Promosi","Kanal")],"Y":[me("Fact_Bulanan","Total Estimasi Kunjungan")]},
    t,"Estimasi Kunjungan per Kanal",order_meas=1)); t+=1000
# scatter representatif: 1 gelembung = kelompok orang (persona x band usia),
# ukuran gelembung = jumlah orang yang diwakili, warna = persona
v.append(visual("scatterChart",16,414,620,288,
    {"X":[me("Fact_Bulanan","Rata Usia (Segmen)")],
     "Y":[me("Fact_Bulanan","Rata Pengeluaran (Segmen)")],
     "Size":[me("Fact_Bulanan","Jumlah Diwakili")],
     "Category":[cocol("Segmen_Representatif","Titik")],
     "Series":[cocol("Segmen_Representatif","Persona")]},
    t,"Segmentasi Pengunjung (I2.2)  -> K2.2  [1 titik = beberapa orang]")); t+=1000
v.append(visual("tableEx",650,414,574,288,
    {"Values":[cocol("Fact_Segmen","Persona"),me("Fact_Bulanan","Jumlah Sampel Pengunjung"),
       me("Fact_Bulanan","Rata-rata Usia"),me("Fact_Bulanan","Rata-rata Pengeluaran")]},
    t,"Karakteristik Persona"));
secs.append(section("Pemasaran (S2)",v))

# ---------- Keuangan (S3) ----------
v=[]; t=1000
v.append(visual("cardVisual",16,16,296,96,{"Data":[me("Fact_Bulanan","Total Pendapatan")]},t,"Total Pendapatan")); t+=1000
v.append(visual("cardVisual",320,16,296,96,{"Data":[me("Fact_Bulanan","Total Biaya")]},t,"Total Biaya")); t+=1000
v.append(visual("cardVisual",624,16,296,96,{"Data":[me("Fact_Bulanan","Total Profit")]},t,"Profit")); t+=1000
v.append(visual("slicer",928,16,296,96,{"Values":[cocol("Dim_Tanggal","Tahun")]},t,"Tahun")); t+=1000
v.append(visual("lineChart",16,124,800,290,
    {"Y":[me("Fact_Bulanan","Pendapatan Aktual"),me("Fact_Bulanan","Pendapatan Proyeksi")],
     "Category":[cocol("Pendapatan_TimeSeries","Tanggal")]},
    t,"Proyeksi Pendapatan (I3.1)  -> K3.1",order_cat=2)); t+=1000
v.append(visual("gauge",830,124,394,290,
    {"Y":[me("Fact_Bulanan","Total Biaya")],
     "TargetValue":[me("Fact_Bulanan","Total Anggaran")]},
    t,"Realisasi vs Anggaran (I3.2)  -> K3.2")); t+=1000
v.append(visual("tableEx",16,424,1208,278,
    {"Values":[cocol("Fact_Bulanan","Bulan"),me("Fact_Bulanan","Total Pendapatan"),
       me("Fact_Bulanan","Total Biaya"),me("Fact_Bulanan","Total Profit")]},
    t,"Rincian Keuangan Bulanan"));
secs.append(section("Keuangan (S3)",v))

layout={"id":0,
 "resourcePackages":[{"resourcePackage":{"name":"SharedResources","type":2,
   "items":[{"type":202,"path":"BaseThemes/CY26SU04.json","name":"CY26SU04"}],"disabled":False}}],
 "sections":secs,
 "config":json.dumps({"version":"5.72",
   "themeCollection":{"baseTheme":{"name":"CY26SU04","type":2,
     "version":{"visual":"2.8.0","report":"3.2.0","page":"2.3.1"}}},
   "activeSectionIndex":0,"defaultDrillFilterOtherVisuals":True,
   "linguisticSchemaSyncVersion":2,
   "settings":{"useNewFilterPaneExperience":True,"allowChangeFilterTypes":True,
     "useStylableVisualContainerHeader":True,"queryLimitOption":6,
     "useEnhancedTooltips":True,"exportDataMode":1,"useDefaultAggregateDisplayName":True}},
   ensure_ascii=False),
 "layoutOptimization":0,
 "pods":[{"name":gid(),"boundSection":secs[0]["name"],"config":"{}"}]}
print("laporan halaman:",len(secs),"| total visual:",sum(len(s["visualContainers"]) for s in secs))

# =====================================================================
# 3) PACKAGE .pbit  (zip; encoding sesuai spesifikasi PBIX/PBIT)
# =====================================================================
def u16(s): return s.encode("utf-16-le")
content_types=('<?xml version="1.0" encoding="utf-8"?>'
 '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
 '<Default Extension="json" ContentType="" />'
 '<Override PartName="/Version" ContentType="" />'
 '<Override PartName="/DataModelSchema" ContentType="" />'
 '<Override PartName="/Report/Layout" ContentType="" />'
 '<Override PartName="/Settings" ContentType="application/json" />'
 '<Override PartName="/Metadata" ContentType="application/json" /></Types>')
settings=json.dumps({"Version":4,"ReportSettings":{},
  "QueriesSettings":{"TypeDetectionEnabled":True,"RelationshipImportEnabled":True}})
metadata=json.dumps({"Version":5,"AutoCreatedRelationships":[],"CreatedFrom":"Desktop"})
theme_bytes=open(REF_THEME,"rb").read()

def _write_pbit():
  os.makedirs(os.path.dirname(OUT_PBIT),exist_ok=True)
  if os.path.exists(OUT_PBIT): os.remove(OUT_PBIT)
  with zipfile.ZipFile(OUT_PBIT,"w",zipfile.ZIP_DEFLATED) as z:
    z.writestr("Version", u16("1.31"))
    z.writestr("DataModelSchema", u16(json.dumps(model,ensure_ascii=False)))
    z.writestr("Report/Layout", u16(json.dumps(layout,ensure_ascii=False)))
    z.writestr("Settings", u16(settings))
    z.writestr("Metadata", u16(metadata))
    z.writestr("Report/StaticResources/SharedResources/BaseThemes/CY26SU04.json", theme_bytes)
    z.writestr("[Content_Types].xml", content_types.encode("utf-8"))
  print("SAVED:",OUT_PBIT, os.path.getsize(OUT_PBIT),"bytes")

if __name__=="__main__":
    _write_pbit()
