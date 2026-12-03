from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..db import get_db

bp = Blueprint("barang", __name__)

BATAS_ANGKA = 1_000_000


def validasi(form):
    """Kembalikan (data, errors). data berisi nilai bersih; errors per field."""
    data = {k: form.get(k, "").strip() for k in ("nama", "kategori", "stok", "penjualan_mingguan")}
    errors = {}

    for k, label, maks in (("nama", "Nama", 100), ("kategori", "Kategori", 50)):
        if not data[k]:
            errors[k] = f"{label} wajib diisi."
        elif len(data[k]) > maks:
            errors[k] = f"{label} maksimal {maks} karakter."
        elif "\x00" in data[k]:  # PostgreSQL menolak karakter NUL
            errors[k] = f"{label} berisi karakter tidak valid."

    for k, label in (("stok", "Stok"), ("penjualan_mingguan", "Penjualan mingguan")):
        s = data[k]
        # isascii+isdigit menolak tanda minus, desimal, dan digit non-Latin; len membatasi sebelum int()
        if s.isascii() and s.isdigit() and len(s) <= 7 and int(s) <= BATAS_ANGKA:
            data[k] = int(s)
        else:
            errors[k] = f"{label} wajib bilangan bulat 0 sampai {BATAS_ANGKA}."

    return data, errors


def ambil_barang(id):
    barang = get_db().execute("SELECT * FROM barang WHERE id = %s", (id,)).fetchone()
    if barang is None:
        abort(404)
    return barang


@bp.get("/barang")
def daftar():
    rows = get_db().execute("SELECT * FROM barang ORDER BY id").fetchall()
    return render_template("barang_list.html", rows=rows)


@bp.route("/barang/tambah", methods=["GET", "POST"])
def tambah():
    data, errors = {}, {}
    if request.method == "POST":
        data, errors = validasi(request.form)
        if not errors:
            get_db().execute(
                "INSERT INTO barang (nama, kategori, stok, penjualan_mingguan) VALUES (%s, %s, %s, %s)",
                (data["nama"], data["kategori"], data["stok"], data["penjualan_mingguan"]),
            )
            flash(f"Barang \"{data['nama']}\" ditambahkan.", "success")
            return redirect(url_for("barang.daftar"))
    return render_template("barang_form.html", judul="Tambah Barang", data=data, errors=errors)


@bp.route("/barang/<int:id>/ubah", methods=["GET", "POST"])
def ubah(id):
    data, errors = ambil_barang(id), {}
    if request.method == "POST":
        data, errors = validasi(request.form)
        if not errors:
            db = get_db()
            with db.transaction():
                db.execute(
                    "UPDATE barang SET nama = %s, kategori = %s, stok = %s, penjualan_mingguan = %s"
                    " WHERE id = %s",
                    (data["nama"], data["kategori"], data["stok"], data["penjualan_mingguan"], id),
                )
                # hasil lama tidak lagi sesuai data, jadi barang kembali "Belum dihitung"
                db.execute("DELETE FROM hasil_fuzzy WHERE barang_id = %s", (id,))
            flash(f"Barang \"{data['nama']}\" diperbarui. Tekan Hitung untuk memperbarui prioritas.", "success")
            return redirect(url_for("barang.daftar"))
    return render_template("barang_form.html", judul="Ubah Barang", data=data, errors=errors)


@bp.post("/barang/<int:id>/hapus")
def hapus(id):
    row = get_db().execute("DELETE FROM barang WHERE id = %s RETURNING nama", (id,)).fetchone()
    if row is None:
        abort(404)
    flash(f"Barang \"{row['nama']}\" dihapus.", "success")
    return redirect(url_for("barang.daftar"))
