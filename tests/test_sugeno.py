import pytest

from app.fuzzy import hitung
from app.fuzzy.sugeno import label_skor


def test_kasus_29_71():
    h = hitung(29, 71)
    assert h["skor"] == 78.44
    assert h["label"] == "Tinggi"
    assert h["derajat"]["stok"] == pytest.approx({"sedikit": 0.7, "cukup": 0.3, "banyak": 0.0})
    assert h["derajat"]["penjualan"] == pytest.approx({"rendah": 0.0, "sedang": 0.3, "tinggi": 0.7})
    assert [a["kode"] for a in h["aturan_aktif"]] == ["R2", "R3", "R5", "R6"]
    assert h["aturan_aktif"][0] == {
        "kode": "R2",
        "kondisi": "Stok Sedikit DAN Penjualan Sedang",
        "alpha": pytest.approx(0.3),
        "z": 85,
        "output": "Tinggi",
        "alpha_z": pytest.approx(25.5),
    }
    assert h["total_alpha"] == pytest.approx(1.6)
    assert h["total_alpha_z"] == pytest.approx(125.5)


@pytest.mark.parametrize("x, kiri, tengah, kanan", [
    (0, 1, 0, 0),
    (20, 1, 0, 0),
    (35, 0.5, 0.5, 0),
    (50, 0, 1, 0),
    (65, 0, 0.5, 0.5),
    (80, 0, 0, 1),
    (100, 0, 0, 1),
])
def test_batas_himpunan(x, kiri, tengah, kanan):
    h = hitung(x, x)
    assert h["derajat"]["stok"] == pytest.approx({"sedikit": kiri, "cukup": tengah, "banyak": kanan})
    assert h["derajat"]["penjualan"] == pytest.approx({"rendah": kiri, "sedang": tengah, "tinggi": kanan})


@pytest.mark.parametrize("stok, penjualan, skor, label", [
    (0, 0, 50.0, "Sedang"),     # R1
    (0, 100, 85.0, "Tinggi"),   # R3
    (100, 0, 20.0, "Rendah"),   # R7
    (100, 100, 50.0, "Sedang"),  # R9
])
def test_sudut(stok, penjualan, skor, label):
    h = hitung(stok, penjualan)
    assert (h["skor"], h["label"]) == (skor, label)
    assert len(h["aturan_aktif"]) == 1


def test_hanya_aturan_alpha_positif():
    for a in hitung(50, 50)["aturan_aktif"]:
        assert a["alpha"] > 0


def test_di_atas_100_dibatasi():
    assert hitung(150, 71) == hitung(100, 71)
    assert hitung(29, 1000000) == hitung(29, 100)


@pytest.mark.parametrize("nilai", [-1, 1.5, "10", True, False, None])
def test_input_tidak_valid(nilai):
    with pytest.raises(ValueError):
        hitung(nilai, 10)
    with pytest.raises(ValueError):
        hitung(10, nilai)


@pytest.mark.parametrize("skor, label", [
    (0, "Rendah"), (39.99, "Rendah"), (40, "Sedang"),
    (69.99, "Sedang"), (70, "Tinggi"), (100, "Tinggi"),
])
def test_label(skor, label):
    assert label_skor(skor) == label
