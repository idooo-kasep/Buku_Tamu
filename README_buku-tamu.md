# Buku Tamu Digital

Sistem manajemen kunjungan tamu berbasis web untuk pos keamanan. Menggantikan buku tamu kertas dengan pencatatan digital yang cepat, terdokumentasi foto, dan siap dilaporkan — dari registrasi kedatangan hingga check-out.

> 🔗 **Demo langsung:** http://202.10.34.60:8005

## Fitur Utama

- **Registrasi tamu berbasis KTP** — pencatatan identitas dengan validasi anti-registrasi ganda
- **Dokumentasi foto langsung** — pengambilan foto tamu melalui kamera perangkat (WebRTC)
- **Tiga jenis kunjungan** — klasifikasi keperluan tamu untuk pelaporan yang lebih tajam
- **Proses check-out** — durasi kunjungan tercatat lengkap
- **Riwayat dengan filter** — pencarian berdasarkan tanggal, nama, dan jenis kunjungan
- **Ekspor Excel & PDF** — laporan siap cetak dan siap olah
- **Dashboard analitik** — grafik statistik kunjungan (Chart.js)
- **Manajemen petugas** — pengelolaan akun petugas pos
- **Backup otomatis dengan rotasi** — data terlindungi dari kehilangan

## Teknologi

| Komponen | Teknologi |
|---|---|
| Backend | Python 3, Flask |
| Database | MySQL |
| Frontend | HTML, Tailwind CSS, JavaScript, Chart.js |
| Lainnya | WebRTC (kamera), ekspor Excel/PDF |

## Instalasi & Menjalankan Lokal

```bash
# 1. Clone repositori
git clone https://github.com/idooo-kasep/<nama-repo-bukutamu>.git
cd <nama-repo-bukutamu>

# 2. Buat virtual environment & install dependensi
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# 3. Siapkan database
mysql -u root -p nama_database < database/schema.sql
mysql -u root -p nama_database < database/seed.sql   # data contoh (opsional)

# 4. Konfigurasi
#    Salin .env.example menjadi .env, isi kredensial database & SECRET_KEY

# 5. Jalankan
python app.py
```

> 📷 Fitur kamera memerlukan HTTPS atau `localhost` agar diizinkan browser.

## Akun Demo

| Peran | Username | Password |
|---|---|---|
| Petugas | _isi sesuai seed_ | _isi sesuai seed_ |

> ⚠️ Struktur database disertakan **tanpa data tamu asli** — data identitas (KTP, foto) adalah data pribadi dan tidak dipublikasikan.

## Lisensi

Dikembangkan oleh [Ridho Firdaus Lubis](https://github.com/idooo-kasep). Silakan gunakan sebagai referensi pembelajaran.
