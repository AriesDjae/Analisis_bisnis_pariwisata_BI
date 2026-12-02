# -*- coding: utf-8 -*-
"""Fixture bersama: warehouse sementara agar tes tidak menimpa warehouse.db.

BI_DB_PATH harus diset SEBELUM modul etl di-import, karena engine SQLAlchemy
dibuat saat import.
"""
import os
import sys
import tempfile

import pytest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_TMP = tempfile.mkdtemp(prefix="bi-test-")
os.environ["BI_DB_PATH"] = os.path.join(_TMP, "warehouse.db")
# pastikan tidak dianggap hosting (cek_kredensial_produksi akan menolak start)
for _k in ("RENDER", "PYTHONANYWHERE_DOMAIN"):
    os.environ.pop(_k, None)

for p in (BASE, os.path.join(BASE, "app")):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture(scope="session")
def warehouse():
    """Bangun warehouse penuh sekali per sesi tes (deterministik, seed 42)."""
    from etl.pipeline import build_full
    metrics = build_full()
    return metrics
