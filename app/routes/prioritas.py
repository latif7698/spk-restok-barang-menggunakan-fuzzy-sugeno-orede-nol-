from flask import Blueprint, abort, flash, redirect, render_template, url_for

from ..db import get_db
from ..fuzzy import hitung

bp = Blueprint("prioritas", __name__)

# LEFT JOIN agar barang tanpa hasil tetap tampil ("Belum dihitung") di bawah
QUERY_PRIORITAS = """
WITH terbaru AS (
  SELECT DISTINCT ON (barang_id) barang_id, skor, label, tanggal_hitung
  FROM hasil_fuzzy
  ORDER BY barang_id, tanggal_hitung DESC, id DESC
)
SELECT b.id, b.nama, b.kategori, b.stok, b.penjualan_mingguan,
       t.skor, t.label, t.tanggal_hitung
FROM barang b
LEFT JOIN terbaru t ON t.barang_id = b.id
ORDER BY t.skor DESC NULLS LAST, b.id ASC
"""


@bp.get("/")
def index():
    rows = get_db().execute(QUERY_PRIORITAS).fetchall()
    ringkasan = {"Tinggi": 0, "Sedang": 0, "Rendah": 0}
    for r in rows:
        if r["label"]:
            ringkasan[r["label"]] += 1
    return render_template("prioritas.html", rows=rows, ringkasan=ringkasan)


@bp.post("/hitung")
def hitung_semua():
    db = get_db()
    barang = db.execute("SELECT id, stok, penjualan_mingguan FROM barang").fetchall()
    if not barang:
        flash("Belum ada data barang. Tambahkan barang terlebih dahulu.", "warning")
        return redirect(url_for("prioritas.index"))

    with db.transaction():
        for b in barang:
            h = hitung(b["stok"], b["penjualan_mingguan"])
            db.execute(
                "INSERT INTO hasil_fuzzy (barang_id, skor, label) VALUES (%s, %s, %s)",
                (b["id"], h["skor"], h["label"]),
            )
    flash(f"Prioritas {len(barang)} barang berhasil dihitung.", "success")
    return redirect(url_for("prioritas.index"))


@bp.get("/detail/<int:id>")
def detail(id):
    db = get_db()
    barang = db.execute("SELECT * FROM barang WHERE id = %s", (id,)).fetchone()
    if barang is None:
        abort(404)
    # rincian selalu dari data saat ini; hasil tersimpan hanya ditampilkan sebagai status
    rincian = hitung(barang["stok"], barang["penjualan_mingguan"])
    terakhir = db.execute(
        "SELECT skor, label, tanggal_hitung FROM hasil_fuzzy"
        " WHERE barang_id = %s ORDER BY tanggal_hitung DESC, id DESC LIMIT 1",
        (id,),
    ).fetchone()
    return render_template("detail.html", barang=barang, rincian=rincian, terakhir=terakhir)
