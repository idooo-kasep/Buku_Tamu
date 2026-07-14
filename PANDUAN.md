# Panduan Setup — Buku Tamu Digital PeTIK

Aplikasi penerimaan tamu untuk pos security. Stack: **Python Flask + MySQL (XAMPP)**, foto **manual via kamera HP**, **responsif di HP**, diakses HP satpam lewat **Bitvise**.

---

## Yang dibutuhkan
- XAMPP (untuk MySQL) — sudah Anda punya
- PyCharm — sudah Anda punya
- Bitvise — untuk membuka akses dari HP satpam
- HP satpam dengan browser (Chrome) dan kamera

---

## LANGKAH 1 — Nyalakan MySQL di XAMPP
1. Buka **XAMPP Control Panel**.
2. Klik **Start** pada baris **Apache** dan **MySQL** (keduanya jadi hijau).

## LANGKAH 2 — Buat Database
1. Buka browser, kunjungi **http://localhost/phpmyadmin**
2. Klik tab **Import** di atas.
3. Klik **Choose File** → pilih file **`database.sql`** dari folder proyek.
4. Klik **Import** (atau **Go**) di bawah.
5. Akan muncul database **`bukutamu_petik`** beserta tabel `staf` dan `kunjungan`, lengkap dengan daftar staf: Direktur, Kepengasuhan, Kurikulum, Dosen PPL, Dosen DM, K3.

> **Sudah pernah import sebelumnya?** Bila database lama masih berisi staf contoh yang lama, jalankan **`reset-staf.sql`**: di phpMyAdmin pilih database `bukutamu_petik` → tab **SQL** → tempel isi file `reset-staf.sql` → **Go**. Riwayat kunjungan lama tetap aman.

## LANGKAH 3 — Buka Proyek di PyCharm
1. Ekstrak file ZIP. Anda akan dapat folder **`bukutamu`**.
2. Di PyCharm: **File → Open** → pilih folder **`bukutamu`**.
3. PyCharm mungkin menawarkan membuat *virtual environment* — terima saja (klik OK).

## LANGKAH 4 — Install Library Python
Buka **Terminal** di dalam PyCharm (menu bawah), lalu ketik:

```bash
pip install -r requirements.txt
```

Tunggu sampai selesai. Yang terpasang: Flask, mysql-connector (database), **openpyxl** (ekspor Excel), dan **reportlab** (ekspor PDF).

## LANGKAH 5 — Cek Konfigurasi (kalau perlu)
Buka file **`config.py`**. Setting default XAMPP sudah benar:
- user: `root`
- password: *(kosong)*

**Hanya** ubah `password` kalau MySQL Anda diberi password. Kalau pakai XAMPP standar, biarkan apa adanya.

## LANGKAH 6 — Jalankan Aplikasi
Di Terminal PyCharm:

```bash
python app.py
```

Akan muncul tulisan:
```
Buka di browser: http://localhost:5000
```

## LANGKAH 7 — Buka di Browser
1. Di komputer XAMPP, buka **http://localhost:5000** untuk mengetes.
2. Untuk HP satpam, lihat bagian **Akses dari HP via Bitvise** di bawah.

---

## Foto Tamu (manual via kamera HP)
Aplikasi tidak lagi memakai webcam stream. Cara kerjanya sekarang:
1. Satpam tap tombol **📸 Ambil Foto**.
2. Di HP, kamera bawaan langsung terbuka → ambil foto tamu → konfirmasi.
3. Foto otomatis dikecilkan (hemat kuota & penyimpanan) lalu tampil sebagai pratinjau.
4. Tap **Ulangi** bila ingin foto ulang.

Foto bersifat **opsional** — bila tamu menolak difoto, registrasi tetap bisa dilanjutkan tanpa foto.

---

## Akses dari HP via Bitvise
Aplikasi sudah berjalan di `host=0.0.0.0` sehingga bisa diakses dari perangkat lain.

**Bila HP berada di jaringan WiFi yang sama dengan komputer XAMPP** (paling sederhana):
1. Di komputer XAMPP, cek IP lokal: buka CMD → ketik `ipconfig` → catat **IPv4 Address** (mis. `192.168.1.10`).
2. Di HP, buka browser ke **http://192.168.1.10:5000**
3. Pastikan Windows Firewall mengizinkan port 5000 (saat pertama `python app.py`, klik **Allow access** bila muncul dialog firewall).

**Bila pakai Bitvise (tunnel ke IP publik / akses luar jaringan):**
1. Jalankan aplikasi: `python app.py` (tetap di port 5000).
2. Di Bitvise, buat **port forwarding** yang mengarahkan port publik Anda ke `localhost:5000` di komputer XAMPP.
3. Bagikan link IP/host hasil Bitvise ke HP satpam.

> Penting soal kamera: foto manual lewat input file **tetap berfungsi di HTTP biasa** (berbeda dengan webcam stream yang butuh HTTPS). Jadi metode foto manual ini cocok untuk akses via IP/Bitvise. Bila nanti link diakses lewat domain HTTPS, semua tetap jalan normal.

---

## Cara Pakai Sehari-hari

**Registrasi tamu**
1. Tap **📸 Ambil Foto** → kamera HP terbuka → potret tamu (bisa **Ulangi**). Boleh dilewati bila tamu menolak.
2. Ketik **No. KTP**. Kalau tamu pernah datang, saran nama+KTP muncul otomatis — tinggal tap.
3. Isi nama, pilih **klasifikasi** (Lembaga / Pribadi), pilih **staf yang ditemui**, isi keperluan.
4. **Jam Masuk**: tanggal terisi otomatis (hari ini). Jam & menit dipilih dari dropdown — sudah default ke waktu sekarang, tinggal sesuaikan bila perlu.
5. Klik **Daftarkan Tamu**.

**Checkout** — di menu **Riwayat**, cari tamu, klik tombol hijau **Checkout** saat tamu pulang.

**Riwayat** — cari berdasarkan **nama tamu, No. KTP, atau nama staf** (satu kotak pencarian untuk semuanya). Filter status (masih di dalam / sudah checkout) dan **rentang tanggal** (dari–sampai). Tersedia tombol cepat **Hari ini / 7 hari / Bulan ini** untuk mengisi periode otomatis. Klik **Detail** untuk lihat foto & data lengkap.

**Ekspor laporan** — di halaman Riwayat ada tombol **📊 Excel** dan **📄 PDF**. File yang dihasilkan **mengikuti filter yang sedang aktif** — misalnya pilih periode 1–30 Juni lalu klik Excel, laporannya hanya berisi kunjungan bulan itu. Cocok untuk laporan bulanan ke lembaga.

**Dashboard** — ringkasan harian/bulanan, per klasifikasi, tamu terbanyak menemui siapa, plus grafik **jam tersibuk**, **hari tersibuk**, dan **rata-rata durasi kunjungan**.

**Staf** — tambah/edit/nonaktifkan nama staf yang muncul di pilihan "Bertemu Dengan". Di halaman ini juga ada panel **Backup Database**.

**Validasi KTP** — No. KTP wajib tepat 16 digit. Saat mengetik, ada penghitung digit (mis. "12 / 16 digit") yang berubah hijau saat sudah 16.

---

## Backup Database

Data tamu penting — sebaiknya dicadangkan rutin. Ada dua cara:

**A. Backup manual (dari aplikasi)**
Buka menu **Staf** → panel **Backup Database** → klik **Buat Backup Sekarang**. File tersimpan di folder `backups/` dengan nama bertanggal.

**B. Backup manual (klik file)**
Klik dua kali **`backup.bat`** di folder proyek. Jendela akan muncul dan membuat backup.

**C. Backup OTOMATIS tiap hari (Windows Task Scheduler)**
1. Buka **Task Scheduler** (cari di Start Menu).
2. Klik **Create Basic Task** → beri nama "Backup Buku Tamu".
3. Trigger: **Daily**, pilih jam (mis. 23:00).
4. Action: **Start a program** → Browse → pilih file **`backup.bat`** di folder proyek.
5. Selesai. Setiap hari pada jam itu, backup dibuat otomatis.

Aplikasi menyimpan **14 backup terakhir** secara otomatis; yang lebih lama dihapus agar tidak menumpuk. Ubah angka ini di `backup.py` (variabel `SIMPAN_TERAKHIR`) bila perlu.

> Backup butuh **mysqldump** dari XAMPP (biasanya sudah ada di `C:\xampp\mysql\bin`). Bila muncul pesan "mysqldump tidak ditemukan", pastikan XAMPP terpasang atau sesuaikan path di `backup.py`.

**Memulihkan dari backup:** buka phpMyAdmin → tab **Import** → pilih file `.sql` dari folder `backups/` → Go.

---

## Tentang Bitvise
Bitvise dipakai untuk meneruskan (port forwarding) port `5000` aplikasi agar bisa diakses HP satpam lewat link IP. Lihat bagian **Akses dari HP via Bitvise** di atas untuk langkahnya.

---

## Masalah Umum

| Masalah | Solusi |
|---|---|
| `Access denied for user 'root'` | Cek `password` di `config.py`. |
| `Can't connect to MySQL` | Pastikan MySQL di XAMPP sudah **Start** (hijau). |
| HP tidak bisa buka aplikasi | Pastikan `python app.py` jalan, firewall izinkan port 5000, dan port forwarding Bitvise mengarah ke `localhost:5000`. |
| Tombol foto tidak buka kamera | Pakai browser Chrome di HP. Saat diminta izin kamera, pilih **Izinkan**. |
| Foto tidak tersimpan | Pastikan folder `static/uploads` ada (sudah disertakan). |
| Port 5000 dipakai | Ubah `APP_PORT` di `config.py`, dan sesuaikan port forwarding Bitvise. |
