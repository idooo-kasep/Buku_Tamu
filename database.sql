-- =====================================================
-- Buku Tamu Digital PeTIK Jombang
-- Skema database MySQL untuk XAMPP / phpMyAdmin
-- =====================================================
-- Cara pakai:
-- 1. Buka phpMyAdmin (http://localhost/phpmyadmin)
-- 2. Tab "Import" -> pilih file ini -> Go
--    ATAU buat database "bukutamu_petik" lalu jalankan isi file ini di tab SQL.
-- =====================================================

CREATE DATABASE IF NOT EXISTS bukutamu_petik
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE bukutamu_petik;

-- ---------- Tabel staf yang bisa ditemui tamu ----------
CREATE TABLE IF NOT EXISTS staf (
  id        INT AUTO_INCREMENT PRIMARY KEY,
  nama      VARCHAR(120) NOT NULL,
  jabatan   VARCHAR(120) DEFAULT NULL,
  aktif     TINYINT(1) NOT NULL DEFAULT 1,
  dibuat    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------- Tabel kunjungan tamu ----------
CREATE TABLE IF NOT EXISTS kunjungan (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  no_ktp          VARCHAR(32) NOT NULL,
  nama_tamu       VARCHAR(150) NOT NULL,
  foto            VARCHAR(255) DEFAULT NULL,        -- nama file foto di static/uploads
  -- Jenis kunjungan: staf (urusan lembaga), mahasantri (jenguk), umum (vendor/instansi/lainnya)
  jenis           ENUM('staf','mahasantri','umum') NOT NULL DEFAULT 'staf',
  klasifikasi     ENUM('lembaga','pribadi') NOT NULL,
  keperluan       TEXT DEFAULT NULL,                -- detail keperluan
  staf_id         INT DEFAULT NULL,                 -- bila jenis=staf
  staf_nama       VARCHAR(150) DEFAULT NULL,        -- salinan nama staf
  nama_mahasantri VARCHAR(150) DEFAULT NULL,        -- bila jenis=mahasantri
  hubungan        VARCHAR(60) DEFAULT NULL,         -- hubungan dgn mahasantri (orang tua/wali/saudara)
  instansi        VARCHAR(150) DEFAULT NULL,        -- bila jenis=umum (nama instansi/vendor)
  jam_masuk       DATETIME NOT NULL,
  jam_checkout    DATETIME DEFAULT NULL,
  keterangan      TEXT DEFAULT NULL,
  dibuat          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_ktp (no_ktp),
  INDEX idx_masuk (jam_masuk),
  INDEX idx_checkout (jam_checkout),
  INDEX idx_jenis (jenis),
  CONSTRAINT fk_staf FOREIGN KEY (staf_id) REFERENCES staf(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------- Data staf PeTIK (dapat diedit lewat menu Staf) ----------
INSERT INTO staf (nama, jabatan) VALUES
  ('Direktur',       'Pimpinan'),
  ('Kepengasuhan',   'Kepengasuhan'),
  ('Kurikulum',      'Akademik'),
  ('Dosen PPL',      'Dosen'),
  ('Dosen DM',       'Dosen'),
  ('K3',             'Keamanan & Keselamatan');
