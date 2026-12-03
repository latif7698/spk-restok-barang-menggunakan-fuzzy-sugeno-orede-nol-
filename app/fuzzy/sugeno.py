"""Fuzzifikasi, inferensi (MIN), dan defuzzifikasi rata-rata terbobot."""
from .membership import derajat_penjualan, derajat_stok
from .rules import ATURAN, Z


def _validasi(nama, x):
    # bool adalah turunan int di Python, jadi ditolak secara eksplisit
    if isinstance(x, bool) or not isinstance(x, int):
        raise ValueError(f"{nama} harus bilangan bulat")
    if x < 0:
        raise ValueError(f"{nama} tidak boleh negatif")
    return min(x, 100)


def label_skor(skor):
    if skor < 40:
        return "Rendah"
    if skor < 70:
        return "Sedang"
    return "Tinggi"


def hitung(stok, penjualan):
    stok = _validasi("stok", stok)
    penjualan = _validasi("penjualan", penjualan)

    # 1. Fuzzifikasi
    derajat = {"stok": derajat_stok(stok), "penjualan": derajat_penjualan(penjualan)}

    # 2. Inferensi: alpha = MIN(derajat stok, derajat penjualan)
    aturan_aktif = []
    for kode, himp_stok, himp_penjualan, output in ATURAN:
        alpha = min(derajat["stok"][himp_stok], derajat["penjualan"][himp_penjualan])
        if alpha > 0:
            z = Z[output]
            aturan_aktif.append({
                "kode": kode,
                "kondisi": f"Stok {himp_stok.capitalize()} DAN Penjualan {himp_penjualan.capitalize()}",
                "alpha": alpha,
                "z": z,
                "output": output,
                "alpha_z": alpha * z,
            })

    # 3. Defuzzifikasi: skor = sum(alpha * z) / sum(alpha)
    # total_alpha > 0 selalu, karena derajat tiap variabel berjumlah 1 pada 0-100
    total_alpha = sum(a["alpha"] for a in aturan_aktif)
    total_alpha_z = sum(a["alpha_z"] for a in aturan_aktif)
    skor = round(total_alpha_z / total_alpha, 2)

    return {
        "skor": skor,
        "label": label_skor(skor),
        "derajat": derajat,
        "aturan_aktif": aturan_aktif,
        "total_alpha": total_alpha,
        "total_alpha_z": total_alpha_z,
    }
