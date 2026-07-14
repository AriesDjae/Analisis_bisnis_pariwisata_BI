@echo off
REM ===================================================================
REM  ETL harian BI Pariwisata Yogyakarta (dipanggil Task Scheduler 00:00)
REM  Menambah 1 hari data tersimulasi + menghitung ulang forecast -> DB
REM ===================================================================
cd /d "%~dp0.."
python -m etl.etl_job --mode daily
