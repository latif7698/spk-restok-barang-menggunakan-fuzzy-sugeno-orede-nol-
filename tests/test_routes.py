from datetime import datetime, timezone

from app import waktu_wib


def tambah(client, nama, stok, penjualan):
    return client.post("/barang/tambah", data={
        "nama": nama, "kategori": "Umum", "stok": str(stok), "penjualan_mingguan": str(penjualan),
    })


def test_waktu_wib():
    assert waktu_wib(datetime(2026, 11, 30, 16, 2, tzinfo=timezone.utc)) == "30-11-2026 23:02 WIB"


def test_hitung_saat_kosong(client, sql):
    r = client.post("/hitung", follow_redirects=True)
    assert "Belum ada data barang. Tambahkan barang terlebih dahulu." in r.get_data(as_text=True)
    assert sql("SELECT count(*) AS n FROM hasil_fuzzy")[0]["n"] == 0


def test_alur_tambah_hitung_urut(client, sql):
    assert tambah(client, "A", 29, 71).status_code == 302
    tambah(client, "B", 100, 0)
    tambah(client, "C", 0, 100)
    r = client.post("/hitung", follow_redirects=True)
    assert "Prioritas 3 barang berhasil dihitung." in r.get_data(as_text=True)

    hasil = sql("SELECT barang_id, skor, label FROM hasil_fuzzy ORDER BY barang_id")
    assert [(h["barang_id"], float(h["skor"]), h["label"]) for h in hasil] == [
        (1, 78.44, "Tinggi"), (2, 20.0, "Rendah"), (3, 85.0, "Tinggi"),
    ]

    # barang baru setelah hitung tampil paling bawah sebagai "Belum dihitung"
    tambah(client, "D", 50, 50)
    html = client.get("/").get_data(as_text=True)
    urutan = [html.index(f"<td>{n}</td>") for n in ("C", "A", "B", "D")]
    assert urutan == sorted(urutan)
    assert "Belum dihitung" in html
    assert "78.44" in html


def test_detail_on_the_fly(client, sql):
    tambah(client, "A", 29, 71)
    html = client.get("/detail/1").get_data(as_text=True)
    assert "Belum dihitung" in html
    assert "R2" in html and "R6" in html and "R1" not in html
    assert "78.44" in html

    client.post("/hitung")
    html = client.get("/detail/1").get_data(as_text=True)
    assert "WIB" in html and "Belum dihitung" not in html


def test_ubah_menghapus_hasil_lama(client, sql):
    tambah(client, "A", 29, 71)
    client.post("/hitung")
    r = client.post("/barang/1/ubah", data={
        "nama": "A2", "kategori": "Umum", "stok": "10", "penjualan_mingguan": "10",
    })
    assert r.status_code == 302
    assert sql("SELECT count(*) AS n FROM hasil_fuzzy")[0]["n"] == 0
    assert sql("SELECT nama, stok FROM barang")[0] == {"nama": "A2", "stok": 10}


def test_input_tidak_valid_tidak_disimpan(client, sql):
    r = tambah(client, "", -1, "x")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Nama wajib diisi." in html and "Stok wajib bilangan bulat" in html
    assert sql("SELECT count(*) AS n FROM barang")[0]["n"] == 0


def test_hapus_dan_404(client, sql):
    tambah(client, "A", 29, 71)
    client.post("/hitung")
    assert client.post("/barang/1/hapus").status_code == 302
    assert sql("SELECT count(*) AS n FROM hasil_fuzzy")[0]["n"] == 0  # ON DELETE CASCADE
    for r in (client.post("/barang/1/hapus"), client.get("/barang/1/ubah"), client.get("/detail/1")):
        assert r.status_code == 404
