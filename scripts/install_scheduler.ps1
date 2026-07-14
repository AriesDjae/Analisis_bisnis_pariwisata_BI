# =====================================================================
#  Mendaftarkan job AUTO-UPDATE ETL ke Windows Task Scheduler.
#  Job berjalan setiap hari pukul 00:00 -> menambah 1 hari data baru
#  (simulasi) + menghitung ulang forecast ke warehouse.db.
#
#  Jalankan sekali (klik-kanan > Run with PowerShell, atau):
#      powershell -ExecutionPolicy Bypass -File scripts\install_scheduler.ps1
#
#  Hapus job:  scripts\uninstall_scheduler.ps1
# =====================================================================

$ErrorActionPreference = "Stop"
$TaskName = "BI_Pariwisata_ETL_Harian"
$ProjDir  = Split-Path -Parent $PSScriptRoot          # folder proyek (parent /scripts)
$Bat      = Join-Path $ProjDir "scripts\run_etl_daily.bat"

if (-not (Test-Path $Bat)) { throw "Tidak menemukan $Bat" }

Write-Host "Proyek : $ProjDir"
Write-Host "Script : $Bat"

# aksi: jalankan .bat harian
$action  = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$Bat`"" -WorkingDirectory $ProjDir

# pemicu: setiap hari 00:00
$trigger = New-ScheduledTaskTrigger -Daily -At 12:00AM

# jalankan walau tidak login (S4U), plus jalan setelah PC menyala bila terlewat
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries `
            -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Write-Host "Job '$TaskName' sudah ada -> memperbarui..."
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger `
    -Settings $settings -Principal $principal `
    -Description "Auto-update ETL BI Pariwisata Yogyakarta (append 1 hari + recompute forecast) setiap 00:00" | Out-Null

Write-Host ""
Write-Host "BERHASIL. Job '$TaskName' terdaftar, berjalan tiap hari 00:00." -ForegroundColor Green
Write-Host "Uji sekarang (tanpa menunggu tengah malam):" -ForegroundColor Yellow
Write-Host "    Start-ScheduledTask -TaskName $TaskName"
Write-Host "Lihat status:  Get-ScheduledTaskInfo -TaskName $TaskName"
