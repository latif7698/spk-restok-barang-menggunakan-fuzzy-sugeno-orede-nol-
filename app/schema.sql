-- Aman dijalankan berulang: IF NOT EXISTS tidak menghapus data yang ada.
CREATE TABLE IF NOT EXISTS barang (
  id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  kategori VARCHAR(50) NOT NULL,
  stok INTEGER NOT NULL CHECK (stok >= 0),
  penjualan_mingguan INTEGER NOT NULL CHECK (penjualan_mingguan >= 0)
);

CREATE TABLE IF NOT EXISTS hasil_fuzzy (
  id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  barang_id INTEGER NOT NULL REFERENCES barang(id) ON DELETE CASCADE,
  skor NUMERIC(5,2) NOT NULL,
  label VARCHAR(10) NOT NULL CHECK (label IN ('Rendah','Sedang','Tinggi')),
  tanggal_hitung TIMESTAMPTZ NOT NULL DEFAULT now()
);
