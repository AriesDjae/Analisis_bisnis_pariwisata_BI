@echo off
REM ===================================================================
REM  Bersih-bersih AMAN: hanya menghapus cache & file sementara.
REM  TIDAK menyentuh data, dataset, chart, dokumen, atau warehouse.db.
REM ===================================================================
cd /d "%~dp0.."
echo Menghapus cache Python (__pycache__) dan file sementara...
for /d /r %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"
del /q /s *.pyc 2>nul
del /q logs\_smoke*.log 2>nul
echo Selesai. Cache dibersihkan (akan dibuat ulang otomatis saat Python jalan).
