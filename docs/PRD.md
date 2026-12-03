# PRD: Prioritas Restok

## Masalah
Aturan stok minimum bersifat kaku dan tidak mempertimbangkan kecepatan penjualan.

## Tujuan
Memberi skor prioritas restok (0-100) dari stok dan penjualan mingguan, beserta penjelasan perhitungannya.

## Pengguna
Pemilik toko atau petugas gudang. Dosen sebagai penilai.

## Kebutuhan fungsional
| ID | Kebutuhan | Kriteria diterima |
|---|---|---|
| F1 | Tambah, ubah, hapus barang | Data tersimpan di database; input tidak valid ditolak dengan pesan |
| F2 | Hitung prioritas | Satu tombol menghitung semua barang dan menyimpan hasil |
| F3 | Daftar prioritas | Terurut dari skor tertinggi, dengan label dan jumlah per label |
| F4 | Detail perhitungan | Menampilkan fuzzifikasi, aturan aktif, dan defuzzifikasi |

## Kebutuhan nonfungsional
- Tampilan terbaca di ponsel
- Rahasia tidak masuk repositori
- Kasus uji: stok 29, penjualan 71 menghasilkan 78.44 (Tinggi)

## Di luar cakupan
Login, impor CSV, integrasi kasir, variabel lead time.
Catatan: tanpa login, siapa pun yang tahu URL bisa mengubah data. Gunakan data contoh saja.

## Selesai jika
F1-F4 berjalan di Render, tes lulus, dan kode ada di GitHub.
