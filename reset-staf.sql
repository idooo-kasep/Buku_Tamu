-- =====================================================
-- Reset daftar staf ke daftar PeTIK terbaru
-- Jalankan di phpMyAdmin (pilih database bukutamu_petik -> tab SQL -> tempel -> Go)
-- =====================================================
-- Catatan: ini hanya mengganti daftar staf.
-- Riwayat kunjungan lama TIDAK terhapus karena nama staf
-- sudah tersalin di kolom staf_nama pada tiap kunjungan.
-- =====================================================

USE bukutamu_petik;

-- Kosongkan tabel staf, lalu isi ulang
DELETE FROM staf;
ALTER TABLE staf AUTO_INCREMENT = 1;

INSERT INTO staf (nama, jabatan) VALUES
  ('Direktur',       'Pimpinan'),
  ('Kepengasuhan',   'Kepengasuhan'),
  ('Kurikulum',      'Akademik'),
  ('Dosen PPL',      'Dosen'),
  ('Dosen DM',       'Dosen'),
  ('K3',             'Keamanan & Keselamatan');
