# Prioritas Restok (Fuzzy Sugeno)
Sistem pendukung keputusan prioritas restok barang berbasis web.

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
Tes route butuh database terpisah: isi `TEST_DATABASE_URL` (isi tabelnya dihapus tiap tes). Tanpa itu, 6 tes route dilewati.

Dokumen ada di folder `docs/`.
