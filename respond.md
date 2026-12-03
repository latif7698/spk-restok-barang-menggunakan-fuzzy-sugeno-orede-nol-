Tahap 3 sudah jadi: route, validasi form, dan template sederhana yang sudah berfungsi. Semua 57 tes lulus di Python 3.13
dengan PostgreSQL 17 di container Docker sementara, yang sudah saya hentikan. Di .venv Windows tanpa database, 51 tes  
 lulus dan 6 tes route dilewati karena butuh database.

Route

- app/routes/prioritas.py:
  - GET / memakai query LEFT JOIN + NULLS LAST sesuai dokumen. Barang yang belum dihitung muncul di bawah.
  - POST /hitung menyimpan semua hasil dalam satu transaksi. Kalau tabel barang kosong, muncul pesan "Belum ada data  
    barang. Tambahkan barang terlebih dahulu."
  - GET /detail/<id> menghitung ulang dari data saat ini dan menampilkan hasil tersimpan terakhir, atau "Belum dihitung".

- app/routes/barang.py:
  - Tambah, ubah, dan hapus barang.
  - Ubah juga menghapus hasil lama dalam transaksi yang sama.
  - ID yang tidak ada menghasilkan 404.

Validasi form

- nama dan kategori di-strip(), wajib diisi, maksimal 100 dan 50 karakter.
- stok dan penjualan_mingguan harus berupa digit 0 sampai 1000000. Akibatnya -1, 1.5, +5, digit non-Latin, dan angka 5000
  digit ditolak.
- Saya juga menolak karakter NUL di nama dan kategori. Ini tambahan dari saya: PostgreSQL menolak karakter itu, dan tanpa
  pengecekan ini halaman akan error 500.

app/**init**.py

- Blueprint prioritas dan barang didaftarkan.
- Ada filter waktu_wib dengan format 30-11-2026 23:02 WIB.
- Error CSRF menampilkan halaman dengan status 400 dan pesan "Sesi formulir kedaluwarsa. Silakan coba lagi."
- Halaman 404 memakai pesan bahasa Indonesia.

Template

- Kelima template mengikuti struktur di CLAUDE.md. Semua form POST memuat csrf_token, dan tombol Hapus meminta konfirmasi
  dulu.
- File baru error.html untuk halaman 404 dan CSRF. File ini tambahan di luar struktur awal dan sudah saya catat di  
  CLAUDE.md.
- style.css masih kosong.

Tes

- Saya menambah conftest.py, test_validasi.py, dan test_routes.py.
- Hal yang dites:
  - urutan daftar prioritas
  - POST /hitung saat kosong
  - skor 78.44 untuk kasus 29/71
  - hasil lama terhapus saat barang diubah
  - cascade saat barang dihapus
  - 404
  - POST tanpa token CSRF ditolak dengan status 400

- Pengecekan manual lewat run.app juga lancar: halaman tampil normal (200), dan POST dengan token yang benar berhasil  
  lalu dialihkan (302).

Konfigurasi Neon

Ada dua database: database utama untuk aplikasi, dan database terpisah untuk tes route. Jangan pakai database utama untuk
tes, karena isi tabelnya dihapus setiap kali tes jalan.

1. Buat project lewat console.neon.tech dengan region AWS Asia Pacific (Singapore). Pilih Connect, aktifkan Connection  
   pooling, lalu salin connection string-nya.
2. Buat database tes. Di console, pilih Databases > New database dengan nama restok_test. Salin juga connection
   string-nya.

   Cara lain dengan CLI (perintah dari ingatan saya, belum saya jalankan di sini):

   npx neonctl auth
   npx neonctl databases create --name restok_test
   npx neonctl connection-string --pooled
   npx neonctl connection-string --pooled --database-name restok_test

3. Isi .env (PowerShell: copy .env.example .env):

   cp .env.example .env
   python -c "import secrets; print(secrets.token_hex(32))"

   Di .env, isi DATABASE_URL dengan connection string database utama dan SECRET_KEY dengan hasil perintah kedua.

4. Buat tabel lalu jalankan aplikasi:

   flask --app run init-db
   flask --app run run --debug

5. Jalankan tes dengan database tes. pytest tidak membaca .env, jadi variabel ini perlu diisi di terminal:

   # bash

   TEST_DATABASE_URL="postgresql://...restok_test?sslmode=require" pytest

   # PowerShell

   $env:TEST_DATABASE_URL="postgresql://...restok_test?sslmode=require"; pytest

Kirim hasil langkah 4 dan 5 ke saya. Pengaturan untuk PgBouncer (prepare_threshold=None) baru terbukti berjalan setelah  
 dicoba ke Neon asli.

Apakah saya lanjut ke tahap 4, yaitu tampilan sesuai DESIGN.md? Isinya warna, font, kartu ringkasan, label berupa teks,  
 tinggi tombol 44px, dan style.css.

Saya belum menguji tampilan di browser sungguhan. Template baru dicek dari isi HTML yang dikembalikan saat tes.

Konteks
Konteks sesi ini sudah tersimpan di codebase-memory, jadi besok bisa langsung lanjut.

- Graph kode: repo sudah diindeks dengan nama project
  mnt-d-8-Kuliah-TI-Kuliah-smt-5-Kecerdasan-Buatan-3-sks-tugas2-kecerdasan-buatan.
  - Folder docs/ dan .env tidak ikut diindeks karena pengaturan tool, jadi docs/ tetap dibaca langsung dari file.
  - Dua baris template (barang_form.html baris 12 dan detail.html baris 5) hanya terbaca sebagian oleh indexer. Ini tidak
    memengaruhi aplikasi.

- Catatan progres: saya simpan sebagai ADR di project yang sama, dengan bagian Konteks, Keputusan, Progres, Berikutnya,  
  dan Terbuka/risiko. Sudah saya cek dan semua bagiannya terbaca.
- Tool knowledge menolak teks catatannya, jadi saya tidak memakainya.

Besok cukup minta "baca ADR project ini lalu lanjut tahap 4". Catatan itu memuat semua keputusan, perintah untuk
menjalankan tes, dan langkah berikutnya, yaitu tahap 4 (tampilan sesuai DESIGN.md).

Hasil indexing menunjukkan file .env sekarang sudah ada. Isinya tidak saya baca karena berisi rahasia, jadi saya belum  
 tahu apakah DATABASE_URL ke Neon sudah benar. README juga masih menyebut "kode aplikasi belum dibuat" dan belum saya  
 ubah
