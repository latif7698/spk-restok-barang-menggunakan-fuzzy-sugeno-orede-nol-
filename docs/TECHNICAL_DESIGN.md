# Technical Design
Spesifikasi fuzzy (himpunan, aturan, rumus) ada di `CLAUDE.md`.

## Skema (`app/schema.sql`)
```sql
CREATE TABLE IF NOT EXISTS barang (
  id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  kategori VARCHAR(50) NOT NULL,
  stok INTEGER NOT NULL CHECK (stok >= 0),
  penjualan_mingguan INTEGER NOT NULL CHECK (penjualan_mingguan >= 0)
);

CREATE TABLE IF NOT EXISTS hasil_fuzzy (
  id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  barang_id INTEGER NOT NULL REFERENCES barang(id) ON DELETE CASCADE,
  skor NUMERIC(5,2) NOT NULL,
  label VARCHAR(10) NOT NULL CHECK (label IN ('Rendah','Sedang','Tinggi')),
  tanggal_hitung TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

## Route
| Method | URL | Fungsi |
|---|---|---|
| GET | `/` | Daftar prioritas (hasil terbaru tiap barang) |
| POST | `/hitung` | Hitung semua barang dalam satu transaksi |
| GET | `/detail/<id>` | Rincian perhitungan dari data saat ini |
| GET | `/barang` | Daftar barang |
| GET, POST | `/barang/tambah` | Form tambah |
| GET, POST | `/barang/<id>/ubah` | Form ubah |
| POST | `/barang/<id>/hapus` | Hapus |

### `GET /`
Semua barang tampil, termasuk yang belum punya hasil. `LEFT JOIN` dari `barang` ke hasil terbaru tiap barang, lalu urutkan di luar CTE:
```sql
WITH terbaru AS (
  SELECT DISTINCT ON (barang_id) barang_id, skor, label, tanggal_hitung
  FROM hasil_fuzzy
  ORDER BY barang_id, tanggal_hitung DESC, id DESC
)
SELECT b.id, b.nama, b.kategori, b.stok, b.penjualan_mingguan,
       t.skor, t.label, t.tanggal_hitung
FROM barang b
LEFT JOIN terbaru t ON t.barang_id = b.id
ORDER BY t.skor DESC NULLS LAST, b.id ASC;
```
- Baris dengan `skor` NULL ditampilkan dengan status "Belum dihitung" dan berada di bawah.
- `id DESC` di CTE hanya pemecah seri jika dua hasil punya `tanggal_hitung` sama.
- Kartu ringkasan menghitung jumlah per label (Tinggi, Sedang, Rendah) dari hasil query yang sama.

### `POST /hitung`
- Jika tabel `barang` kosong: tidak menulis apa pun, flash (kategori `warning`) "Belum ada data barang. Tambahkan barang terlebih dahulu.", redirect ke `/`.
- Jika ada: panggil `hitung(stok, penjualan_mingguan)` untuk tiap barang, `INSERT` ke `hasil_fuzzy` (`barang_id`, `skor`, `label`) dalam satu transaksi, flash (kategori `success`) "Prioritas {n} barang berhasil dihitung.", redirect ke `/`.
- Hasil lama tidak dihapus; tampilan memakai hasil terbaru.

### `GET /detail/<id>`
- Ambil barang; jika tidak ada, 404.
- Rincian (fuzzifikasi, aturan aktif, defuzzifikasi) selalu dihitung ulang on-the-fly dengan `hitung(barang.stok, barang.penjualan_mingguan)`, tidak dibaca dari `hasil_fuzzy`.
- Tampilkan juga hasil tersimpan terakhir:
  ```sql
  SELECT skor, label, tanggal_hitung FROM hasil_fuzzy
  WHERE barang_id = %s ORDER BY tanggal_hitung DESC, id DESC LIMIT 1;
  ```
  Jika tidak ada baris, tampilkan "Belum dihitung". Hasil tersimpan selalu sesuai data saat ini karena hasil lama dihapus saat barang diubah.

### `POST /barang/<id>/hapus`
Hanya POST dengan token CSRF. Konfirmasi di browser sebelum submit. ID tidak ada menghasilkan 404. Setelah hapus: flash, redirect ke `/barang`.

## Antarmuka modul fuzzy
`hitung(stok, penjualan)` di `app/fuzzy/sugeno.py`, diekspor dari `app/fuzzy/__init__.py`.

### Validasi input
1. Setiap argumen harus bertipe `int` dan bukan `bool` (`isinstance(x, bool) or not isinstance(x, int)`). Jika tidak, `ValueError`.
2. Nilai `< 0` menghasilkan `ValueError`.
3. Setelah lolos validasi, nilai dibatasi: `x = min(x, 100)`.

### Penomoran aturan
Urutan baris lalu kolom tabel aturan di `CLAUDE.md`:

| Kode | Stok | Penjualan | Output |
|---|---|---|---|
| R1 | Sedikit | Rendah | Sedang |
| R2 | Sedikit | Sedang | Tinggi |
| R3 | Sedikit | Tinggi | Tinggi |
| R4 | Cukup | Rendah | Rendah |
| R5 | Cukup | Sedang | Sedang |
| R6 | Cukup | Tinggi | Tinggi |
| R7 | Banyak | Rendah | Rendah |
| R8 | Banyak | Sedang | Rendah |
| R9 | Banyak | Tinggi | Sedang |

### Nilai kembalian
Dictionary dengan kunci tetap. Contoh untuk `hitung(29, 71)`:
```python
{
    "skor": 78.44,                 # round(total_alpha_z / total_alpha, 2)
    "label": "Tinggi",             # "Rendah" | "Sedang" | "Tinggi", dari skor yang sudah dibulatkan
    "derajat": {
        "stok":      {"sedikit": 0.7, "cukup": 0.3, "banyak": 0.0},
        "penjualan": {"rendah": 0.0, "sedang": 0.3, "tinggi": 0.7},
    },
    "aturan_aktif": [              # hanya alpha > 0, urut kode R1..R9
        {"kode": "R2", "kondisi": "Stok Sedikit DAN Penjualan Sedang",
         "alpha": 0.3, "z": 85, "output": "Tinggi", "alpha_z": 25.5},
        {"kode": "R3", "kondisi": "Stok Sedikit DAN Penjualan Tinggi",
         "alpha": 0.7, "z": 85, "output": "Tinggi", "alpha_z": 59.5},
        {"kode": "R5", "kondisi": "Stok Cukup DAN Penjualan Sedang",
         "alpha": 0.3, "z": 50, "output": "Sedang", "alpha_z": 15.0},
        {"kode": "R6", "kondisi": "Stok Cukup DAN Penjualan Tinggi",
         "alpha": 0.3, "z": 85, "output": "Tinggi", "alpha_z": 25.5},
    ],
    "total_alpha": 1.6,
    "total_alpha_z": 125.5,
}
```
- `skor` bertipe `float` 2 desimal. `derajat`, `alpha`, `alpha_z`, dan total tidak dibulatkan (float, bandingkan dengan `pytest.approx`). Pembulatan untuk tampilan dilakukan di template.
- `derajat` dihitung dari nilai yang sudah dibatasi ke 100.
- Untuk input 0-100, derajat tiap variabel berjumlah 1, sehingga minimal satu aturan aktif dan `total_alpha > 0`. Tidak perlu penanganan pembagian nol.

## Validasi form barang (server)
Dilakukan di route, bukan di modul fuzzy. Pesan kesalahan per field dalam bahasa Indonesia, ditampilkan di bawah input; form dirender ulang dengan nilai yang sudah diisi.

| Field | Aturan |
|---|---|
| `nama` | `.strip()`, wajib, maks 100 karakter |
| `kategori` | `.strip()`, wajib, maks 50 karakter |
| `stok` | `.strip()`, wajib, `int(...)` berhasil, `0 <= x <= 1000000` |
| `penjualan_mingguan` | `.strip()`, wajib, `int(...)` berhasil, `0 <= x <= 1000000` |

- Teks seperti `"1.5"`, `"abc"`, atau kosong ditolak.
- Batas 1.000.000 di bawah batas `INTEGER` PostgreSQL (2.147.483.647).

## Keamanan form
- `CSRFProtect(app)` dari Flask-WTF diaktifkan global di `create_app()`. Semua POST tanpa token valid ditolak.
- Setiap `<form method="post">` (form barang, tombol Hitung, tombol Hapus) memuat `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`.
- `CSRFError` ditangani dengan pesan bahasa Indonesia ("Sesi formulir kedaluwarsa. Silakan coba lagi.") dan status 400.

## Konfigurasi runtime
- `run.py` memuat `.env` dengan `python-dotenv` jika terpasang (`try: from dotenv import load_dotenv` / `except ImportError`), lalu mengekspos `app = create_app()` untuk `gunicorn run:app` dan `flask --app run`.
- `create_app(test_config=None)`: membaca `SECRET_KEY` dan `DATABASE_URL` dari environment, lalu `app.config.update(test_config)` jika diberikan. Tes dapat mengisi `TESTING=True`, `SECRET_KEY`, `DATABASE_URL`, dan `WTF_CSRF_ENABLED=False`.
- Jika `SECRET_KEY` kosong dan bukan mode testing, `create_app()` gagal dengan pesan jelas.
- `DATABASE_URL` baru dipakai saat koneksi dibuka, sehingga tes modul fuzzy tidak butuh database.
- `pytest.ini` memuat `pythonpath = .` agar `import app` berjalan dari root proyek.

## Format waktu
- `tanggal_hitung` disimpan sebagai `TIMESTAMPTZ` (UTC).
- Di UI ditampilkan dalam WIB (Asia/Jakarta) lewat filter Jinja, format `30-11-2026 23:02 WIB`.
- Konversi memakai `timezone(timedelta(hours=7))` dari pustaka standar. Asia/Jakarta tetap UTC+7 tanpa DST, dan cara ini tidak butuh paket `tzdata` di Windows.

## Format angka
- Pemisah desimal titik (contoh `78.44`).
- Skor: 2 desimal. Derajat, alpha, alpha x z, dan total di halaman detail: 4 desimal.

## Ketentuan
- Nilai asli disimpan; pembatasan ke 100 hanya saat perhitungan.
- Skor dibulatkan 2 desimal, lalu diberi label.
- Saat barang diubah, hasil lamanya dihapus dan ditandai "Belum dihitung".
- Hasil terbaru diambil dengan `DISTINCT ON (barang_id)` diurutkan `tanggal_hitung DESC`.
- ID yang tidak ada menghasilkan 404.

## Tes
- Kasus 29/71: `skor == 78.44`, label Tinggi, `aturan_aktif` berisi R2, R3, R5, R6, `total_alpha ≈ 1.6`, `total_alpha_z ≈ 125.5`.
- Batas himpunan 0, 20, 50, 80, 100.
- Input di atas 100 sama hasilnya dengan 100.
- Input negatif, `float`, `str`, dan `bool` menghasilkan `ValueError`.
- Validasi form dan penolakan POST tanpa CSRF: tanpa database.
- Route (`tests/test_routes.py`): butuh `TEST_DATABASE_URL` ke database terpisah karena tabel di-`TRUNCATE` tiap tes; dilewati jika kosong.
