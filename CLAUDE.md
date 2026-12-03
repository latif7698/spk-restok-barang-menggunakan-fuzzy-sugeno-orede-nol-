/

# CLAUDE.md

## Proyek

Sistem Pendukung Keputusan Prioritas Restok Barang menggunakan Fuzzy Sugeno orde nol, berbasis web.
Tugas kuliah kecerdasan buatan: utamakan kode sederhana yang mudah dijelaskan.

## Teknologi

Python 3.13, Flask, Flask-WTF (CSRF), PostgreSQL di Neon (psycopg 3), Jinja2, Bootstrap (CDN), gunicorn, pytest.
Deployment: Render. Repositori: GitHub.

## Dokumen

Baca sesuai kebutuhan: `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/TECHNICAL_DESIGN.md`, `docs/DESIGN.md`, `docs/DEPLOYMENT.md`.

## Struktur file

```
fuzzy-restok/
├── CLAUDE.md
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── .python-version
├── .env.example
├── .gitignore
├── docs/                   # PRD, arsitektur, desain, deployment
├── run.py                  # titik masuk aplikasi
├── app/
│   ├── __init__.py         # create_app()
│   ├── db.py               # koneksi dan inisialisasi database
│   ├── schema.sql          # tabel barang, hasil_fuzzy
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── barang.py       # CRUD barang
│   │   └── prioritas.py    # hitung dan tampilkan prioritas
│   ├── fuzzy/
│   │   ├── __init__.py
│   │   ├── membership.py   # fungsi keanggotaan
│   │   ├── rules.py        # 9 aturan dan nilai z
│   │   └── sugeno.py       # fuzzifikasi, inferensi, defuzzifikasi
│   ├── templates/
│   │   ├── base.html
│   │   ├── barang_list.html
│   │   ├── barang_form.html
│   │   ├── prioritas.html
│   │   ├── detail.html     # langkah perhitungan
│   │   ├── error.html      # halaman 404 dan error CSRF
│   │   └── _komponen.html  # macro ikon, lencana, kartu statistik, kepala/kaki tabel
│   └── static/
│       ├── style.css
│       └── app.js          # cari, sortir, paginasi tabel, menu geser
└── tests/
    └── test_sugeno.py
```

## Spesifikasi fuzzy

Input: `stok` (unit) dan `penjualan` (unit/minggu), rentang 0-100.
Nilai di atas 100 dibatasi menjadi 100. Nilai negatif ditolak.

| Himpunan         | Bentuk     | Titik                          |
| ---------------- | ---------- | ------------------------------ |
| Sedikit / Rendah | bahu kiri  | 1 jika x <= 20, 0 jika x >= 50 |
| Cukup / Sedang   | segitiga   | 20, 50, 80                     |
| Banyak / Tinggi  | bahu kanan | 0 jika x <= 50, 1 jika x >= 80 |

Output z: Rendah = 20, Sedang = 50, Tinggi = 85.

| Stok \ Penjualan | Rendah | Sedang | Tinggi |
| ---------------- | ------ | ------ | ------ |
| Sedikit          | Sedang | Tinggi | Tinggi |
| Cukup            | Rendah | Sedang | Tinggi |
| Banyak           | Rendah | Rendah | Sedang |

- Operator AND: MIN
- Defuzzifikasi: sum(alpha \* z) / sum(alpha)
- Skor dibulatkan 2 desimal sebelum diberi label
- Label: skor < 40 Rendah, 40 sampai < 70 Sedang, >= 70 Tinggi
- Kasus uji: stok 29, penjualan 71 menghasilkan skor 78.44 (Tinggi)

## Database

- `barang`: id, nama, kategori, stok, penjualan_mingguan
- `hasil_fuzzy`: id, barang_id, skor, label, tanggal_hitung

## Aturan agent

1. Baca file ini sebelum mengubah kode.
2. Kerjakan bertahap: logika fuzzy, tes, database, route, lalu tampilan.
3. Tulis logika fuzzy sendiri, tanpa library fuzzy.
4. Pisahkan logika: `app/fuzzy/` tidak boleh mengimpor Flask atau mengakses database.
5. Jangan ubah himpunan, aturan, atau nilai z tanpa persetujuan. Jika diubah, perbarui file ini dan tes.
6. Gunakan query berparameter untuk semua akses SQL.
7. Validasi semua input form di server. Semua form POST memakai token CSRF.
8. Teks antarmuka dalam bahasa Indonesia. Komentar singkat pada bagian perhitungan.
9. Jangan menambah dependensi atau fitur di luar spesifikasi tanpa bertanya.
10. Jalankan `pytest` setelah perubahan dan laporkan hasil apa adanya.
11. Rahasia hanya di `.env` (lokal) atau environment variable Render. Jangan di-commit atau dicetak ke log.
12. `init-db` tidak boleh menghapus data yang sudah ada.

## Perintah

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
flask --app run init-db
flask --app run run --debug
pytest
```
