# -*- coding: utf-8 -*-
import pytest


@pytest.fixture
def client(warehouse):
    import server
    server.app.config["TESTING"] = True
    with server.app.test_client() as c:
        yield c


def login(client, user, pw, next_=None):
    url = "/login" + (f"?next={next_}" if next_ else "")
    return client.post(url, data={"username": user, "password": pw})


def test_halaman_butuh_login(client):
    r = client.get("/keuangan")
    assert r.status_code == 302
    assert "/login" in r.headers["Location"]


def test_password_salah_ditolak(client):
    r = login(client, "admin", "salah")
    assert r.status_code == 200
    assert "Username atau password salah" in r.get_data(as_text=True)
    assert client.get("/overview").status_code == 302


def test_login_mengarah_ke_dashboard_peran(client):
    r = login(client, "keuangan", "s3")
    assert r.headers["Location"].endswith("/keuangan")


@pytest.mark.parametrize("target", [
    "https://evil.example/x", "//evil.example/x", r"/\evil.example", "javascript:alert(1)",
])
def test_next_eksternal_diabaikan(client, target):
    r = login(client, "operasional", "s1", next_=target)
    assert r.headers["Location"].endswith("/operasional")


def test_next_lokal_dipakai(client):
    r = login(client, "operasional", "s1", next_="/pemasaran")
    assert r.headers["Location"].endswith("/pemasaran")


def test_peran_lain_hanya_melihat_ringkasan(client):
    login(client, "operasional", "s1")
    penuh = client.get("/operasional")
    ringkas = client.get("/keuangan")
    assert penuh.status_code == ringkas.status_code == 200
    # halaman ringkasan memakai template summary.html, bukan dashboard penuh
    assert penuh.get_data(as_text=True) != ringkas.get_data(as_text=True)


@pytest.mark.parametrize("halaman", ["/overview", "/operasional", "/pemasaran", "/keuangan"])
def test_admin_bisa_membuka_semua_dashboard(client, halaman):
    login(client, "admin", "admin")
    assert client.get(halaman).status_code == 200


def test_petunjuk_akun_demo_disembunyikan_saat_hosting(client, monkeypatch):
    assert "Akun demo" in client.get("/login").get_data(as_text=True)
    monkeypatch.setenv("RENDER", "true")
    assert "Akun demo" not in client.get("/login").get_data(as_text=True)
