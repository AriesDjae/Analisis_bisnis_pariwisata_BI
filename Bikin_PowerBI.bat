@echo off
REM ============================================================
REM  Klik dua kali file ini untuk membangun ulang Power BI
REM  dan langsung membukanya.
REM ============================================================
cd /d "%~dp0"

echo Membangun Power BI dari analisis terbaru...
echo.

REM jalankan pembangun (coba 'py', lalu 'python')
py bikin_powerbi.py
if errorlevel 1 python bikin_powerbi.py
if errorlevel 1 goto :error

echo.
echo Membuka Power BI Desktop...
start "" "PowerBI\BI_Pariwisata_Yogyakarta.pbip"
goto :selesai

:error
echo.
echo Terjadi kesalahan. Periksa pesan di atas.

:selesai
echo.
pause
