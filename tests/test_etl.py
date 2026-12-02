# -*- coding: utf-8 -*-
import datetime as dt

import pandas as pd
import pytest

from etl import config as C
from etl import db


def test_db_diarahkan_ke_lokasi_sementara():
    assert "bi-test-" in C.DB_PATH


@pytest.mark.parametrize("masuk, keluar", [
    ("Pebruari", "Februari"), ("Nopember", "November"),
    (" Maret ", "Maret"), ("Desember", "Desember"),
])
def test_norm_bulan_menyeragamkan_ejaan_bps(masuk, keluar):
    assert C.norm_bulan(masuk) == keluar


def test_bobot_destinasi_berjumlah_satu():
    assert sum(share for share, _ in C.DESTINASI.values()) == pytest.approx(1.0)


def test_build_full_mengisi_semua_tabel_dan_metrik_wajar(warehouse):
    for t in ["fact_kunjungan_harian", "fact_forecast_harian", "fact_kepadatan_jam",
              "fact_promosi", "dim_kanal", "fact_segmen", "fact_pendapatan_bulanan",
              "fact_forecast_pendapatan", "fact_variance", "fact_destinasi",
              "kpi_overview", "meta_insight", "meta_run"]:
        assert db.table_exists(t), t
    assert 0 < warehouse["mape_visit"] < 30
    assert 0 < warehouse["mape_rev"] < 40
    assert 0 < warehouse["r2_kanal"] <= 1
    assert len(db.read_table("fact_forecast_harian")) == 7
    assert len(db.read_table("fact_forecast_pendapatan")) == 3


def test_deret_harian_terkalibrasi_ke_total_bulanan_resmi(warehouse):
    harian = db.read_table("fact_kunjungan_harian")
    per_bulan = harian.groupby(["Tahun", "Bulan_no"])["Pengunjung"].sum()
    anchor = pd.read_excel(C.ANCHOR_XLSX, sheet_name="Pendapatan")
    anchor["bid"] = anchor["Bulan"].map(C.norm_bulan).map(C.BID)
    resmi = anchor.set_index(["Tahun", "bid"])["Total Pengunjung"]
    for (tahun, bulan), total in resmi.items():
        assert per_bulan.loc[(tahun, bulan)] == int(total)
    assert (harian["Pengunjung"] > 0).all()


def test_simulasi_harian_menambah_tepat_satu_hari(warehouse):
    from etl.simulate import simulate_next_day

    sebelum = db.read_table("fact_kunjungan_harian")
    terakhir = pd.to_datetime(sebelum["Tanggal"]).max().date()

    res = simulate_next_day()
    assert res["status"] == "ok"
    assert res["tanggal"] == str(terakhir + dt.timedelta(days=1))
    assert res["pengunjung"] > 0

    sesudah = db.read_table("fact_kunjungan_harian")
    assert len(sesudah) == len(sebelum) + 1

    # tanggal yang sudah ada tidak boleh ditambahkan dua kali
    ulang = simulate_next_day(target_date=terakhir)
    assert ulang["status"] == "skip"
    assert len(db.read_table("fact_kunjungan_harian")) == len(sesudah)


def test_kredensial_cadangan_ditolak_saat_hosting(monkeypatch):
    monkeypatch.setenv("RENDER", "true")
    with pytest.raises(RuntimeError, match="PW_ADMIN"):
        C.cek_kredensial_produksi()


def test_kredensial_cadangan_boleh_di_laptop():
    C.cek_kredensial_produksi()  # tidak melempar
