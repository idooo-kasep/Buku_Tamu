"""
=====================================================
Backup Database Otomatis — Buku Tamu PeTIK
=====================================================
Membuat cadangan (backup) database ke file .sql bertanggal,
lalu menyimpan hanya beberapa backup terbaru (sisanya dihapus).

CARA PAKAI:
  python backup.py

Backup tersimpan di folder: backups/
Nama file: bukutamu_YYYYMMDD_HHMMSS.sql

OTOMATIS TIAP HARI (Windows Task Scheduler):
  Lihat PANDUAN.md bagian "Backup Database Otomatis".
=====================================================
"""

import os
import sys
import glob
import subprocess
from datetime import datetime

from config import DB_CONFIG

# Berapa banyak file backup yang disimpan (sisanya dihapus otomatis)
SIMPAN_TERAKHIR = 14  # ~2 minggu bila backup harian

BACKUP_DIR = "backups"


def cari_mysqldump():
    """Cari lokasi mysqldump. XAMPP biasanya di C:\\xampp\\mysql\\bin."""
    kandidat = [
        "mysqldump",  # bila sudah ada di PATH
        r"C:\xampp\mysql\bin\mysqldump.exe",
        r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqldump.exe",
        "/usr/bin/mysqldump",
        "/usr/local/bin/mysqldump",
    ]
    for k in kandidat:
        if k == "mysqldump":
            # cek apakah ada di PATH
            try:
                subprocess.run([k, "--version"], capture_output=True, check=True)
                return k
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        elif os.path.isfile(k):
            return k
    return None


def buat_backup():
    os.makedirs(BACKUP_DIR, exist_ok=True)

    mysqldump = cari_mysqldump()
    if not mysqldump:
        print("[GAGAL] mysqldump tidak ditemukan.")
        print("        Pastikan XAMPP terpasang, atau edit path di backup.py.")
        return None

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nama_file = os.path.join(BACKUP_DIR, f"bukutamu_{stamp}.sql")

    cmd = [
        mysqldump,
        f"--host={DB_CONFIG['host']}",
        f"--port={DB_CONFIG.get('port', 3306)}",
        f"--user={DB_CONFIG['user']}",
    ]
    if DB_CONFIG.get("password"):
        cmd.append(f"--password={DB_CONFIG['password']}")
    cmd += ["--databases", DB_CONFIG["database"], "--routines", "--events"]

    try:
        with open(nama_file, "w", encoding="utf-8") as f:
            hasil = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
        if hasil.returncode != 0:
            print("[GAGAL] mysqldump error:")
            print(hasil.stderr)
            if os.path.exists(nama_file):
                os.remove(nama_file)
            return None
    except Exception as e:
        print(f"[GAGAL] {e}")
        return None

    ukuran = os.path.getsize(nama_file) / 1024
    print(f"[OK] Backup dibuat: {nama_file} ({ukuran:.1f} KB)")
    return nama_file


def bersihkan_lama():
    """Hapus backup lama, simpan hanya SIMPAN_TERAKHIR file terbaru."""
    files = sorted(glob.glob(os.path.join(BACKUP_DIR, "bukutamu_*.sql")))
    if len(files) > SIMPAN_TERAKHIR:
        for f in files[:-SIMPAN_TERAKHIR]:
            try:
                os.remove(f)
                print(f"[BERSIH] Hapus backup lama: {os.path.basename(f)}")
            except OSError:
                pass


if __name__ == "__main__":
    print("=" * 50)
    print("  Backup Database Buku Tamu PeTIK")
    print(f"  Waktu: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("=" * 50)
    hasil = buat_backup()
    if hasil:
        bersihkan_lama()
        print("Selesai.")
        sys.exit(0)
    else:
        print("Backup tidak berhasil. Periksa pesan di atas.")
        sys.exit(1)
