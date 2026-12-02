# -*- coding: utf-8 -*-
"""
Server dashboard BI Pariwisata Yogyakarta (Flask).

Satu server di http://localhost:8000 dengan LOGIN PERAN:
  - operasional (S1), pemasaran (S2), keuangan (S3), admin (semua)
Tiap peran melihat dashboard PENUH miliknya; saat membuka dashboard peran lain
hanya ditampilkan RINGKASAN (garis besar). Tombol 'Simulasi Sekarang' memicu
auto-update harian (menambah 1 hari data + recompute forecast).
"""
import os
import sys
import hmac
import functools

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify)

from etl import config as C
from etl import etl_job
import data_access as D

app = Flask(__name__)
C.cek_kredensial_produksi()
app.secret_key = C.SECRET_KEY

# metadata halaman dashboard (owner = peran pemilik data penuh)
PAGES = {
    "overview":    {"owner": "ALL", "judul": "Overview", "stakeholder": "Semua",
                    "ikon": "📊"},
    "operasional": {"owner": "S1", "judul": "Operasional", "stakeholder": "S1 · Kepala Operasional",
                    "ikon": "🎯"},
    "pemasaran":   {"owner": "S2", "judul": "Pemasaran", "stakeholder": "S2 · Manajer Pemasaran",
                    "ikon": "📣"},
    "keuangan":    {"owner": "S3", "judul": "Keuangan", "stakeholder": "S3 · Manajer Keuangan",
                    "ikon": "💰"},
}


# --- auth helper -----------------------------------------------------------
def login_required(f):
    @functools.wraps(f)
    def wrap(*a, **kw):
        if "user" not in session:
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrap


def _aman_next(target: str | None) -> str | None:
    """Terima hanya path lokal ("/overview"), tolak URL eksternal seperti
    "//evil.com" atau "https://evil.com" agar ?next= tidak jadi open redirect."""
    if not target or not target.startswith("/"):
        return None
    if target.startswith("//") or "\\" in target:
        return None
    return target


def can_full(owner: str) -> bool:
    """True bila peran user berhak melihat data PENUH halaman ini."""
    role = session.get("role")
    return role == "ALL" or role == owner or owner == "ALL"


@app.context_processor
def inject_globals():
    return {"PAGES": PAGES, "session": session,
            "last_update": D.last_update() if "user" in session else None,
            "current": request.endpoint}


# --- routes ----------------------------------------------------------------
@app.route("/")
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return redirect(url_for(C.ROLE_HOME.get(session.get("role"), "overview")))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username", "").strip().lower()
        p = request.form.get("password", "")
        acc = C.USERS.get(u)
        if acc and hmac.compare_digest(acc["password"].encode(), p.encode()):
            session["user"] = u
            session["role"] = acc["role"]
            session["nama"] = acc["nama"]
            return redirect(_aman_next(request.args.get("next"))
                            or url_for(C.ROLE_HOME.get(acc["role"], "overview")))
        flash("Username atau password salah.")
    # Petunjuk akun demo hanya benar untuk password cadangan; di hosting
    # password diambil dari env var sehingga petunjuk itu menyesatkan.
    return render_template("login.html", tampilkan_demo=not C.di_hosting())


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/overview")
@login_required
def overview():
    tahun = request.args.get("tahun", "all")
    return render_template("overview.html", page="overview",
                           data=D.overview_data(tahun))


@app.route("/operasional")
@login_required
def operasional():
    owner = PAGES["operasional"]["owner"]
    if can_full(owner):
        hari = request.args.get("hari", "semua")
        return render_template("operasional.html", page="operasional",
                               full=True, data=D.operasional_data(hari))
    return render_template("summary.html", page="operasional", full=False,
                           cards=D.summary_cards(owner))


@app.route("/pemasaran")
@login_required
def pemasaran():
    owner = PAGES["pemasaran"]["owner"]
    if can_full(owner):
        return render_template("pemasaran.html", page="pemasaran",
                               full=True, data=D.pemasaran_data())
    return render_template("summary.html", page="pemasaran", full=False,
                           cards=D.summary_cards(owner))


@app.route("/keuangan")
@login_required
def keuangan():
    owner = PAGES["keuangan"]["owner"]
    if can_full(owner):
        return render_template("keuangan.html", page="keuangan",
                               full=True, data=D.keuangan_data())
    return render_template("summary.html", page="keuangan", full=False,
                           cards=D.summary_cards(owner))


@app.route("/simulate", methods=["POST"])
@login_required
def simulate():
    """Picu auto-update harian secara manual (demo tanpa menunggu 00:00)."""
    try:
        res = etl_job.run("daily")
        if res.get("status") == "ok":
            flash(f"✅ Simulasi berhasil: hari {res['tanggal']} "
                  f"= {res['pengunjung']:,} pengunjung. Forecast diperbarui.")
        else:
            flash(f"ℹ️ {res.get('alasan', 'tidak ada perubahan')}")
    except Exception as e:
        flash(f"❌ Gagal simulasi: {e}")
    return redirect(request.referrer or url_for("overview"))


@app.route("/api/status")
@login_required
def api_status():
    return jsonify(D.last_update())


if __name__ == "__main__":
    print("Dashboard BI Pariwisata Yogyakarta -> http://localhost:8000")
    app.run(host="127.0.0.1", port=8000, debug=False)
