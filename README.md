# Prioritas Restok (Fuzzy Sugeno)
Sistem pendukung keputusan prioritas restok barang berbasis web.

Status: dokumen perencanaan sudah ada, kode aplikasi belum dibuat.
Perintah di bawah berlaku setelah kode selesai.

## Menjalankan lokal
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env             # Windows: copy .env.example .env
flask --app run init-db
flask --app run run --debug
pytest
```
Dokumen ada di folder `docs/`.
