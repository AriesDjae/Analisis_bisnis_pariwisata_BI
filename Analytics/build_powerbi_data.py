# -*- coding: utf-8 -*-
"""Siapkan tabel fakta & dimensi bersih (CSV) untuk model Power BI (PBIP).
Sumber: Data_Tambahan_Sesuai_85_93_99.xlsx + Dataset_Sintetik_Granular.xlsx + results.json."""
import json, calendar
import numpy as np, pandas as pd

BASE=r"D:/Project/Machine_Learning/Analisis_bisnis_pariwisata_BI"
DATA=f"{BASE}/Data"; OUT=f"{BASE}/PowerBI/data"
R=json.load(open(f"{BASE}/Analytics/results.json",encoding="utf-8"))
BULAN=["Januari","Februari","Maret","April","Mei","Juni","Juli","Agustus",
       "September","Oktober","November","Desember"]
FIX={"Pebruari":"Februari","Nopember":"November"}
nb=lambda b:FIX.get(str(b).strip(),str(b).strip())
BID={b:i+1 for i,b in enumerate(BULAN)}

def w(df,name):
    df.to_csv(f"{OUT}/{name}.csv",index=False,encoding="utf-8")
    print(f"  {name}.csv  ({len(df)} baris, {len(df.columns)} kolom)")

# ---------- Dim_Tanggal (2022-01-01 .. 2025-03-31) ----------
d=pd.date_range("2022-01-01","2025-03-31",freq="D")
hari_id=["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
dim=pd.DataFrame({"Tanggal":d})
dim["Tahun"]=dim.Tanggal.dt.year
dim["BulanNo"]=dim.Tanggal.dt.month
dim["NamaBulan"]=dim.BulanNo.map({i+1:b for i,b in enumerate(BULAN)})
dim["Kuartal"]="Q"+dim.Tanggal.dt.quarter.astype(str)
dim["NamaHari"]=dim.Tanggal.dt.dayofweek.map({i:h for i,h in enumerate(hari_id)})
dim["JenisHari"]=np.where(dim.Tanggal.dt.dayofweek>=5,"Akhir Pekan","Hari Kerja")
dim["TahunBulan"]=dim.Tanggal.dt.strftime("%Y-%m")
dim["AwalBulan"]=dim.Tanggal.values.astype("datetime64[M]")
w(dim,"Dim_Tanggal")

# ---------- Fakta bulanan (pendapatan + biaya) ----------
pend=pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx",sheet_name="Pendapatan")
biay=pd.read_excel(f"{DATA}/Data_Tambahan_Sesuai_85_93_99.xlsx",sheet_name="Biaya")
for df in (pend,biay): df["Bulan"]=df["Bulan"].map(nb)
m=pend.merge(biay.drop(columns=["Total Pendapatan"]),on=["Tahun","Bulan"])
m["BulanNo"]=m["Bulan"].map(BID)
m["Tanggal"]=pd.to_datetime(dict(year=m.Tahun,month=m.BulanNo,day=1))
m["TahunBulan"]=m.Tanggal.dt.strftime("%Y-%m")
m["Profit"]=m["Total Pendapatan"]-m["Total Biaya"]
m=m.sort_values("Tanggal")
fb=m.rename(columns={"Total Pengunjung":"TotalPengunjung","Pendapatan Tiket":"PendapatanTiket",
    "Pendapatan Parkir":"PendapatanParkir","Pendapatan Tenant":"PendapatanTenant",
    "Total Pendapatan":"TotalPendapatan","Biaya Operasional":"BiayaOperasional",
    "Biaya Promosi":"BiayaPromosi","Biaya Perawatan":"BiayaPerawatan","Total Biaya":"TotalBiaya"})
fb=fb[["Tanggal","Tahun","Bulan","BulanNo","TahunBulan","TotalPengunjung","PendapatanTiket",
       "PendapatanParkir","PendapatanTenant","TotalPendapatan","BiayaOperasional",
       "BiayaPromosi","BiayaPerawatan","TotalBiaya","Profit"]]
w(fb,"Fact_Bulanan")

# ---------- Fakta kunjungan harian ----------
kh=pd.read_excel(f"{DATA}/Dataset_Sintetik_Granular.xlsx",sheet_name="Kunjungan_Harian")
kh["Tanggal"]=pd.to_datetime(kh["Tanggal"])
kh=kh[["Tanggal","Pengunjung"]].sort_values("Tanggal")
w(kh,"Fact_Kunjungan_Harian")

# ---------- Time series kunjungan: aktual + prediksi 7 hari ----------
hist=kh.tail(56).copy(); hist["Aktual"]=hist["Pengunjung"]; hist["Prediksi"]=np.nan
fc=R["I1.1"]["forecast_7d"]
fdates=pd.date_range("2025-01-01",periods=7,freq="D")
fut=pd.DataFrame({"Tanggal":fdates,"Aktual":np.nan,"Prediksi":list(fc.values())})
# sambungkan titik terakhir aktual ke garis prediksi
bridge=hist.iloc[[-1]].copy(); bridge["Prediksi"]=bridge["Aktual"]
ts=pd.concat([hist[["Tanggal","Aktual","Prediksi"]],
              bridge[["Tanggal","Aktual","Prediksi"]],fut],ignore_index=True)
w(ts,"Kunjungan_TimeSeries")

# ---------- Time series pendapatan: aktual + proyeksi 3 bulan ----------
pa=fb[["Tanggal","TotalPendapatan"]].rename(columns={"TotalPendapatan":"Aktual"}).copy()
pa["Proyeksi"]=np.nan
proj=R["I3.1"]["proyeksi_3bln"]
pdates=pd.date_range("2025-01-01",periods=3,freq="MS")
pf=pd.DataFrame({"Tanggal":pdates,"Aktual":np.nan,"Proyeksi":list(proj.values())})
br=pa.iloc[[-1]].copy(); br["Proyeksi"]=br["Aktual"]
pts=pd.concat([pa,br,pf],ignore_index=True).sort_values("Tanggal")
w(pts,"Pendapatan_TimeSeries")

# ---------- Fakta promosi per kanal ----------
pr=pd.read_excel(f"{DATA}/Dataset_Sintetik_Granular.xlsx",sheet_name="Promosi_Kanal")
pr["Bulan"]=pr["Bulan"].map(nb); pr["BulanNo"]=pr["Bulan"].map(BID)
pr["Tanggal"]=pd.to_datetime(dict(year=pr.Tahun,month=pr.BulanNo,day=1))
pr=pr.rename(columns={"Kanal Promosi":"Kanal","Biaya Promosi":"BiayaPromosi",
                      "Estimasi Pengunjung":"EstimasiPengunjung"})
pr["EfektivitasPerJuta"]=pr["Kanal"].map(
    {k:round(v,1) for k,v in R["I2.1"]["koef_per_juta"].items()})
pr=pr[["Tanggal","Tahun","Bulan","Kanal","BiayaPromosi","EstimasiPengunjung","EfektivitasPerJuta"]]
w(pr,"Fact_Promosi")

# ---------- Segmen pengunjung + persona ----------
sg=pd.read_excel(f"{DATA}/Dataset_Sintetik_Granular.xlsx",sheet_name="Segmen_Pengunjung")
cm=sg.groupby("Klaster").agg(Usia=("Usia","mean"),Spend=("Pengeluaran","mean"),
                             Romb=("Rombongan","mean")).reset_index()
def persona(r):
    if r.Spend>700000: return "Wisatawan Premium"
    if r.Romb>=3: return "Keluarga/Rombongan"
    if r.Usia<26: return "Anak Muda/Backpacker"
    return "Wisatawan Reguler"
kmap={r.Klaster:persona(r) for r in cm.itertuples()}
sg["Persona"]=sg["Klaster"].map(kmap)
sg=sg.rename(columns={"LamaKunjungan_jam":"LamaKunjunganJam"})
sg=sg.reset_index(drop=True); sg["ID"]=sg.index+1
w(sg[["ID","Asal","Usia","Pengeluaran","LamaKunjunganJam","Rombongan","Persona"]],"Fact_Segmen")

# ---------- Titik representatif segmen (1 titik = beberapa orang) ----------
# dikelompokkan per persona x band-usia 3 tahun; ukuran titik = jumlah orang diwakili
rep=sg.copy(); rep["UsiaBand"]=(rep["Usia"]//3*3).astype(int)
rep=rep.groupby(["Persona","UsiaBand"]).agg(
    RataUsia=("Usia","mean"), RataPengeluaran=("Pengeluaran","mean"),
    Jumlah=("ID","count"), RataRombongan=("Rombongan","mean")).reset_index()
rep=rep[rep["Jumlah"]>=3].reset_index(drop=True)          # buang band terlalu kecil
rep["RataUsia"]=rep["RataUsia"].round(1)
rep["RataPengeluaran"]=rep["RataPengeluaran"].round(-3)
rep["RataRombongan"]=rep["RataRombongan"].round(1)
rep["Titik"]=rep.index+1
w(rep[["Titik","Persona","RataUsia","RataPengeluaran","Jumlah","RataRombongan"]],"Segmen_Representatif")

# ---------- Kepadatan jam (long) ----------
kp=pd.read_excel(f"{DATA}/Dataset_Sintetik_Granular.xlsx",sheet_name="Kepadatan_Jam")
kp=kp.rename(columns={kp.columns[0]:"Jam"})
hari_cols=["Sen","Sel","Rab","Kam","Jum","Sab","Min"]
long=kp.melt(id_vars=["Jam","Klaster"],value_vars=hari_cols,
             var_name="Hari",value_name="Pengunjung")
hari_ord={h:i for i,h in enumerate(hari_cols)}
long["HariNo"]=long["Hari"].map(hari_ord)
w(long,"Fact_KepadatanJam")

# ---------- Anggaran vs realisasi ----------
ag=pd.read_excel(f"{DATA}/Dataset_Sintetik_Granular.xlsx",sheet_name="Anggaran_Bulanan")
ag["Bulan"]=ag["Bulan"].map(nb); ag["BulanNo"]=ag["Bulan"].map(BID)
ag["Tanggal"]=pd.to_datetime(dict(year=ag.Tahun,month=ag.BulanNo,day=1))
cols=[c for c in ag.columns if c.startswith("Anggaran ")]
ag=ag.rename(columns={c:"Anggaran"+c.split()[-1] for c in cols})
keep=["Tanggal","Tahun","Bulan"]+[ "Anggaran"+x for x in ["Operasional","Promosi","Perawatan"]
        if "Anggaran"+x in ag.columns]
w(ag[keep],"Anggaran")

print("SELESAI -> PowerBI/data/*.csv")
