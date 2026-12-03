# Deployment

## 1. Neon

1. Buat project, pilih region terdekat (misalnya Singapore).
2. Salin pooled connection string ke `.env` sebagai `DATABASE_URL`.
3. Dari laptop jalankan `flask --app run init-db` (Render gratis tidak menyediakan shell).

## 2. GitHub

Buat repositori kosong, lalu:

```
git init
git add .
git status          # pastikan .env tidak ikut
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/USERNAME/fuzzy-restok.git
git push -u origin main
```

## 3. Render

Lakukan setelah kode aplikasi selesai dan berjalan lokal.

1. New > Web Service, hubungkan repositori.
2. Runtime: Python 3
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn run:app`
5. Environment: `DATABASE_URL`, `
SECRET_KEY`
6. Region: samakan atau dekatkan dengan Neon.

Buat SECRET_KEY: `python -c "import secrets; print(secrets.token_hex(32))"`

## Catatan paket gratis Render

- Layanan tidur setelah 15 menit tanpa trafik; bangun lagi sekitar 1 menit. Buka sebelum presentasi.
- Kuota 750 jam instance per bulan per workspace.
- File lokal hilang saat restart atau deploy ulang.
- Versi Python mengikuti `.python-version`, kecuali variabel `PYTHON_VERSION` diisi.

## Cek setelah deploy

Tambah barang 29/71, tekan Hitung, pastikan skor 78.44.
