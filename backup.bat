@echo off
REM ============================================
REM  Backup Database Buku Tamu PeTIK
REM  Jalankan file ini (klik 2x) atau jadwalkan
REM  lewat Windows Task Scheduler untuk backup
REM  otomatis tiap hari.
REM ============================================

REM Pindah ke folder tempat file ini berada
cd /d "%~dp0"

REM Jalankan skrip backup
python backup.py

REM Tahan jendela agar pesan terbaca (hapus baris ini bila dijadwalkan)
pause
