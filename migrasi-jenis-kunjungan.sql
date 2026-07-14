-- =====================================================
-- Migrasi: tambah fitur jenis kunjungan (staf/mahasantri/umum)
-- Jalankan SEKALI di phpMyAdmin bila database lama sudah ada.
-- phpMyAdmin -> pilih database bukutamu_petik -> tab SQL -> tempel -> Go
-- =====================================================
-- Aman: data kunjungan lama tetap utuh. Kunjungan lama otomatis
-- dianggap jenis 'staf' (sesuai perilaku sebelumnya).
-- =====================================================

USE bukutamu_petik;

-- Tambah kolom baru (abaikan error "Duplicate column" bila sudah pernah dijalankan)
ALTER TABLE kunjungan
  ADD COLUMN jenis ENUM('staf','mahasantri','umum') NOT NULL DEFAULT 'staf' AFTER foto,
  ADD COLUMN nama_mahasantri VARCHAR(150) DEFAULT NULL AFTER staf_nama,
  ADD COLUMN hubungan VARCHAR(60) DEFAULT NULL AFTER nama_mahasantri,
  ADD COLUMN instansi VARCHAR(150) DEFAULT NULL AFTER hubungan;

-- Tambah index untuk jenis
ALTER TABLE kunjungan ADD INDEX idx_jenis (jenis);
