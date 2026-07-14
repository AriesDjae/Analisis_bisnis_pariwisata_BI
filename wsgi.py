# -*- coding: utf-8 -*-
"""
Entry point WSGI untuk hosting (Render, PythonAnywhere, dll):

    gunicorn wsgi:app

Lokal tetap pakai `python app/server.py` seperti biasa — file ini tidak
mengubah cara itu.

Kenapa perlu: app/ bukan package (tidak ada __init__.py) dan server.py memanggil
`import data_access`, jadi folder app/ harus ada di sys.path sebelum server
di-import. Saat dijalankan sebagai skrip hal ini terjadi otomatis; saat di-import
oleh gunicorn, tidak.
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE, "app")):
    if p not in sys.path:
        sys.path.insert(0, p)

from server import app  # noqa: E402  (harus setelah sys.path disiapkan)

__all__ = ["app"]
