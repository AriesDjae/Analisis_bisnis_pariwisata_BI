@echo off
REM ===================================================================
REM  Menjalankan server dashboard BI di http://localhost:8000
REM  Login: operasional/s1 · pemasaran/s2 · keuangan/s3 · admin/admin
REM ===================================================================
cd /d "%~dp0.."
echo Membuka dashboard BI Pariwisata Yogyakarta di http://localhost:8000 ...
start "" http://localhost:8000
python app\server.py
pause
