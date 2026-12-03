"""Fungsi keanggotaan. Stok dan penjualan memakai titik yang sama: 20, 50, 80."""


def bahu_kiri(x, a, b):
    # 1 jika x <= a, 0 jika x >= b, turun linear di antaranya
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return (b - x) / (b - a)


def segitiga(x, a, b, c):
    # 0 di luar (a, c), puncak 1 di b
    if x <= a or x >= c:
        return 0.0
    if x <= b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def bahu_kanan(x, a, b):
    # 0 jika x <= a, 1 jika x >= b, naik linear di antaranya
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return (x - a) / (b - a)


def derajat_stok(x):
    return {
        "sedikit": bahu_kiri(x, 20, 50),
        "cukup": segitiga(x, 20, 50, 80),
        "banyak": bahu_kanan(x, 50, 80),
    }


def derajat_penjualan(x):
    return {
        "rendah": bahu_kiri(x, 20, 50),
        "sedang": segitiga(x, 20, 50, 80),
        "tinggi": bahu_kanan(x, 50, 80),
    }
