import pytest

from app import create_app
from app.routes.barang import validasi

VALID = {"nama": "  Beras  ", "kategori": " Sembako ", "stok": " 29 ", "penjualan_mingguan": "71"}


def test_valid_dan_strip():
    data, errors = validasi(VALID)
    assert errors == {}
    assert data == {"nama": "Beras", "kategori": "Sembako", "stok": 29, "penjualan_mingguan": 71}


@pytest.mark.parametrize("field, nilai", [
    ("nama", ""), ("nama", "   "), ("nama", "a" * 101), ("nama", "a\x00b"),
    ("kategori", ""), ("kategori", "a" * 51),
    ("stok", ""), ("stok", "-1"), ("stok", "1.5"), ("stok", "abc"), ("stok", "1000001"),
    ("stok", "٣"), ("stok", "9" * 5000),
    ("penjualan_mingguan", ""), ("penjualan_mingguan", "+5"),
])
def test_tidak_valid(field, nilai):
    _, errors = validasi({**VALID, field: nilai})
    assert list(errors) == [field]


@pytest.mark.parametrize("field, nilai", [
    ("nama", "a" * 100), ("kategori", "a" * 50), ("stok", "0"), ("stok", "1000000"),
])
def test_batas_valid(field, nilai):
    assert validasi({**VALID, field: nilai})[1] == {}


def test_post_tanpa_csrf_ditolak():
    app = create_app({"TESTING": True, "SECRET_KEY": "tes"})
    client = app.test_client()
    for url in ("/hitung", "/barang/tambah", "/barang/1/hapus", "/barang/1/ubah"):
        r = client.post(url, data=VALID)
        assert r.status_code == 400
        assert "Sesi formulir kedaluwarsa" in r.get_data(as_text=True)
