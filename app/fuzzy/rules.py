"""Basis aturan dan nilai z (konstanta Sugeno orde nol)."""

Z = {"Rendah": 20, "Sedang": 50, "Tinggi": 85}

# (kode, himpunan stok, himpunan penjualan, output); urut baris lalu kolom tabel aturan
ATURAN = [
    ("R1", "sedikit", "rendah", "Sedang"),
    ("R2", "sedikit", "sedang", "Tinggi"),
    ("R3", "sedikit", "tinggi", "Tinggi"),
    ("R4", "cukup", "rendah", "Rendah"),
    ("R5", "cukup", "sedang", "Sedang"),
    ("R6", "cukup", "tinggi", "Tinggi"),
    ("R7", "banyak", "rendah", "Rendah"),
    ("R8", "banyak", "sedang", "Rendah"),
    ("R9", "banyak", "tinggi", "Sedang"),
]
