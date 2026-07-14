# Menghapus job auto-update ETL dari Task Scheduler.
$TaskName = "BI_Pariwisata_ETL_Harian"
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "Job '$TaskName' dihapus." -ForegroundColor Green
} else {
    Write-Host "Job '$TaskName' tidak ditemukan."
}
