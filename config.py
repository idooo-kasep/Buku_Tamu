# =====================================================
# Konfigurasi koneksi database
# Sesuaikan jika setting MySQL XAMPP Anda berbeda.
# =====================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",          # default XAMPP
    "password": "",          # default XAMPP kosong; isi jika Anda set password
    "database": "bukutamu_petik",
    "port": 3306,
}

# Folder penyimpanan foto tamu
UPLOAD_FOLDER = "static/uploads"

# Port tempat aplikasi berjalan (buka di http://localhost:5000)
APP_PORT = 5000
