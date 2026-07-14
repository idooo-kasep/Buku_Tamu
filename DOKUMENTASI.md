# DOKUMENTASI APLIKASI
# Buku Tamu Digital — Pos Keamanan PeTIK Jombang

---

## 1. Identitas Aplikasi

| | |
|---|---|
| **Nama Aplikasi** | Buku Tamu Digital PeTIK Jombang |
| **Jenis** | Aplikasi web (berbasis browser) |
| **Lingkungan** | PeTIK Jombang — bekerja sama dengan YBM PLN (Yayasan Baitul Maal PLN) |
| **Pengguna** | Petugas keamanan (satpam) di pos jaga |
| **Platform** | Komputer pos jaga + HP satpam (responsif) |

---

## 2. Latar Belakang

Pencatatan tamu di pos keamanan kampus selama ini umumnya masih manual menggunakan buku tulis. Cara ini memiliki beberapa kelemahan: data sulit dicari kembali, rawan hilang atau rusak, tidak ada foto tamu, tidak bisa direkap otomatis untuk laporan, dan sulit memantau siapa saja tamu yang masih berada di dalam area kampus.

Aplikasi Buku Tamu Digital ini dibuat untuk menggantikan pencatatan manual tersebut dengan sistem digital yang cepat, rapi, aman, dan dapat menghasilkan laporan secara otomatis. Aplikasi dirancang khusus untuk kebutuhan lingkungan pendidikan PeTIK Jombang, termasuk membedakan kunjungan untuk urusan lembaga, kunjungan orang tua/wali yang menjenguk mahasantri, serta tamu umum seperti vendor dan instansi.

---

## 3. Tujuan

1. Mempercepat dan merapikan proses pencatatan tamu di pos keamanan.
2. Menyimpan data tamu secara digital lengkap dengan foto.
3. Membedakan jenis kunjungan: urusan staf/lembaga, jenguk mahasantri, dan tamu umum.
4. Memudahkan pemantauan tamu yang masih berada di dalam (belum checkout).
5. Menyediakan laporan kunjungan (harian/bulanan) dalam bentuk Excel dan PDF.
6. Menyediakan dashboard statistik untuk membantu pengambilan keputusan.
7. Menjaga keamanan data melalui fitur backup.

---

## 4. Fitur Aplikasi

### 4.0 Beranda
Halaman utama saat aplikasi dibuka. Menampilkan salam sesuai waktu, ringkasan kunjungan hari ini (tamu masuk, masih di dalam, bulan ini, total), tombol akses cepat, dan daftar ringkas tamu yang masih di dalam.

### 4.1 Registrasi Tamu
- Input data tamu: No. KTP (validasi 16 digit), nama, foto, jenis kunjungan, keperluan, jam masuk, dan keterangan.
- **Tiga jenis kunjungan:**
  - **Urusan Staf/Lembaga** — memilih nama staf yang ditemui.
  - **Jenguk Mahasantri** — mengisi nama mahasantri yang dikunjungi dan hubungan (orang tua/wali/saudara).
  - **Tamu Umum** — mengisi nama instansi/vendor.
- **Foto tamu** diambil langsung dari kamera HP satpam (opsional, bila tamu bersedia).
- **Saran No. KTP otomatis** — bila tamu pernah berkunjung, datanya muncul otomatis sehingga tidak perlu mengetik ulang.
- **Jam masuk** — tanggal otomatis (real-time), jam dipilih.

### 4.2 Tamu Aktif (Masih di Dalam)
- Daftar khusus tamu yang **belum checkout**, beserta **durasi** sudah berapa lama di dalam (ditandai warna: hijau aman, kuning agak lama, merah terlalu lama).
- **Checkout cepat** langsung dari daftar dengan **konfirmasi** agar tidak salah pencet.
- Pencarian cepat berdasarkan nama atau No. KTP.
- Otomatis diperbarui setiap menit.

### 4.3 Riwayat Kunjungan
- Menampilkan seluruh riwayat kunjungan lengkap dengan foto.
- **Pencarian** berdasarkan nama tamu, No. KTP, atau nama staf/mahasantri/instansi.
- **Filter** berdasarkan status (masih di dalam / sudah checkout) dan rentang tanggal.
- **Checkout** tamu saat tamu meninggalkan area.
- **Detail lengkap** setiap kunjungan dalam tampilan modal.

### 4.4 Ekspor Laporan
- Ekspor data ke **Excel (.xlsx)** dan **PDF**, mengikuti filter yang aktif.
- Cocok untuk laporan harian maupun bulanan kepada pihak lembaga.

### 4.5 Dashboard Statistik
- Ringkasan: tamu hari ini, masih di dalam, tamu bulan ini, total kunjungan.
- Grafik: tren 7 hari, tren 6 bulan, per jenis kunjungan, per klasifikasi, tamu terbanyak ditemui, jam tersibuk, hari tersibuk, dan rata-rata durasi kunjungan.

### 4.6 Pengaturan
- **Kelola staf** — tambah, ubah, nonaktifkan daftar staf.
- **Backup database** — manual (tombol) maupun otomatis (terjadwal harian).

### 4.7 Antarmuka (UI/UX)
- **Menu samping (sidebar)** dengan ikon dan label, dapat **diciutkan** menjadi ikon saja agar layar lebih lega.
- **Bar atas (topbar)** menampilkan nama halaman, jam & tanggal real-time, serta indikator **jumlah tamu yang masih di dalam**.
- **Indikator badge** pada menu Riwayat menampilkan jumlah tamu yang belum checkout.
- **Responsif** — di HP, menu samping otomatis berubah menjadi menu geser (off-canvas).

---

## 5. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| **Bahasa pemrograman** | Python |
| **Framework web** | Flask |
| **Database** | MySQL (melalui XAMPP) |
| **Antarmuka** | HTML, CSS, JavaScript |
| **Library ekspor** | openpyxl (Excel), reportlab (PDF) |
| **Akses kamera** | Kamera HP via input file HTML |
| **Akses jarak jauh** | Bitvise (port forwarding) |
| **Editor** | PyCharm |

Aplikasi bersifat **single-page per fungsi** dengan komunikasi data antara browser dan server menggunakan format JSON melalui API.

---

## 6. Rancangan Basis Data

Aplikasi menggunakan dua tabel utama:

### Tabel `staf`
Menyimpan daftar staf yang dapat ditemui tamu.

| Kolom | Tipe | Keterangan |
|---|---|---|
| id | INT (PK) | Nomor urut staf |
| nama | VARCHAR | Nama staf |
| jabatan | VARCHAR | Jabatan (opsional) |
| aktif | TINYINT | 1 = aktif, 0 = nonaktif |
| dibuat | TIMESTAMP | Waktu data dibuat |

### Tabel `kunjungan`
Menyimpan seluruh data kunjungan tamu.

| Kolom | Tipe | Keterangan |
|---|---|---|
| id | INT (PK) | Nomor urut kunjungan |
| no_ktp | VARCHAR | Nomor KTP tamu (16 digit) |
| nama_tamu | VARCHAR | Nama tamu |
| foto | VARCHAR | Nama file foto tamu |
| jenis | ENUM | staf / mahasantri / umum |
| klasifikasi | ENUM | lembaga / pribadi |
| keperluan | TEXT | Keperluan berkunjung |
| staf_id | INT (FK) | Relasi ke tabel staf (bila jenis = staf) |
| staf_nama | VARCHAR | Salinan nama staf (untuk arsip) |
| nama_mahasantri | VARCHAR | Nama mahasantri (bila jenis = mahasantri) |
| hubungan | VARCHAR | Hubungan dengan mahasantri |
| instansi | VARCHAR | Nama instansi (bila jenis = umum) |
| jam_masuk | DATETIME | Waktu tamu masuk |
| jam_checkout | DATETIME | Waktu tamu keluar |
| keterangan | TEXT | Catatan tambahan |
| dibuat | TIMESTAMP | Waktu data dibuat |

**Relasi:** Tabel `kunjungan` terhubung ke tabel `staf` melalui `staf_id` (relasi satu staf bisa menerima banyak kunjungan). Nama staf juga disalin ke kolom `staf_nama` agar riwayat tetap utuh meskipun data staf diubah atau dinonaktifkan.

---

## 7. Alur Penggunaan

### Alur Registrasi Tamu
```
Tamu datang ke pos
        │
        ▼
Satpam ambil foto tamu (opsional)
        │
        ▼
Satpam input No. KTP  ──► (jika pernah datang, data muncul otomatis)
        │
        ▼
Pilih jenis kunjungan:
  • Urusan Staf   → pilih nama staf
  • Jenguk        → isi nama mahasantri + hubungan
  • Tamu Umum     → isi nama instansi
        │
        ▼
Isi keperluan + jam masuk
        │
        ▼
Klik "Daftarkan Tamu" ──► Data tersimpan
```

### Alur Checkout
```
Tamu hendak pulang
        │
        ▼
Satpam buka menu Riwayat ──► cari nama tamu
        │
        ▼
Klik tombol "Checkout" ──► jam keluar tercatat
```

---

## 8. Keunggulan Aplikasi

1. **Sesuai konteks pesantren/kampus** — membedakan kunjungan orang tua mahasantri, urusan lembaga, dan tamu umum.
2. **Mudah dipakai satpam** — tombol besar, alur sederhana, responsif di HP.
3. **Data aman** — tersimpan digital, dilengkapi foto, dan ada backup otomatis.
4. **Laporan otomatis** — ekspor Excel/PDF untuk kebutuhan administrasi.
5. **Anti-data ganda** — satu tamu tidak bisa terdaftar dua kali tanpa checkout, mencegah data dobel.
6. **Pemantauan real-time** — dashboard dan daftar tamu yang masih di dalam.

---

## 9. Saran Pengembangan Lanjutan

Beberapa fitur yang dapat ditambahkan di masa depan:
- Login petugas (mencatat shift satpam yang bertugas).
- Cetak kartu tamu dengan QR code untuk checkout cepat.
- Notifikasi otomatis ke staf/pengasuh saat ada tamu.
- Integrasi dengan data mahasantri resmi.
- Pra-registrasi tamu (mendaftar sebelum datang).

---

*Dokumen ini disusun sebagai panduan dan penjelasan teknis aplikasi Buku Tamu Digital Pos Keamanan PeTIK Jombang.*
