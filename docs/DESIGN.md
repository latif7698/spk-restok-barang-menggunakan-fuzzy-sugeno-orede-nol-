# Desain UI

Acuan: mockup "CRM Dashboard Customers List" (Figma Community), 1 layar: daftar pelanggan dengan sidebar, kartu statistik, dan tabel.
Nilai warna dan ukuran diperkirakan dari gambar. Jika ada file Figma, nilai di sana yang dipakai.

## Gaya

| Elemen                | Nilai                                                                     |
| --------------------- | ------------------------------------------------------------------------- |
| Latar halaman / kartu | #F7F8FD / #FFFFFF, garis tabel #EEF0F6                                    |
| Teks                  | utama #1F2037, sekunder #8B8FA3 (label, header kolom, placeholder)        |
| Aksen                 | #5B3DF5 (menu aktif, tombol halaman aktif, ikon aktif)                    |
| Gradasi kartu Pro     | #E9A5F1 ke #5B3DF5, teks putih, tombol putih teks aksen                   |
| Ikon statistik        | lingkaran #D9F8EC, ikon hijau #12B886                                     |
| Naik / turun          | naik #12A150 (panah atas), turun #E5484D (panah bawah)                    |
| Status Active         | latar #B8F0D8, garis dan teks #0F7B55                                     |
| Status Inactive       | latar #FFC9CC, garis dan teks #C0272D                                     |
| Font                  | Poppins (judul tebal, isi reguler 12 sampai 13px, label 11px)             |
| Sudut                 | kartu 20px, tombol status 4px, kolom cari dan sortir 10px, menu aktif 8px |
| Bayangan              | kartu sangat halus (blur lebar, opasitas di bawah 8%)                     |

## Layout

- Tiga lajur: rel ikon sempit (sekitar 73px), sidebar menu (sekitar 190px), area konten.
- Rel ikon: logo di atas, 6 ikon menu (aktif = kotak aksen dengan ikon putih), foto profil di bawah.
- Sidebar: logo "Dashboard" dengan label v.01, menu Dashboard, Product, Customers, Income, Promote, Help. Menu bercabang diberi panah kanan. Menu aktif berlatar aksen dengan teks putih dan panah putih.
- Bawah sidebar: kartu gradasi "Upgrade to PRO" dengan tombol "Get Pro Now!", lalu profil (foto, nama, jabatan, panah buka).
- Konten: sapaan "Hello {nama}" dan kolom cari di kanan atas, kartu statistik, lalu kartu tabel.

## Layar: Customers

- Kartu statistik (1 kartu, 3 kolom dipisah garis tipis vertikal):
  - Total Customers: 5,423, naik 16% bulan ini
  - Members: 1,893, turun 1% bulan ini
  - Active Now: 189, dengan deretan avatar kecil bertumpuk
  - Tiap kolom: ikon dalam lingkaran, label kecil abu, angka besar tebal, keterangan tren
- Kartu tabel:
  - Kepala: judul "All Customers" (tebal), subjudul "Active Members" berwarna hijau, kolom cari dan dropdown "Short by : Newest" di kanan.
  - Kolom: Customer Name, Company, Phone Number, Email, Country, Status.
  - Header kolom abu kecil, baris dipisah garis tipis, tinggi baris sekitar 42px, tanpa warna selang-seling.
  - Status berupa lencana kecil bergaris dengan teks "Active" atau "Inactive".
  - Kaki: teks "Showing data 1 to 8 of 256K entries" (abu) di kiri; paginasi di kanan: tombol panah, 1 2 3 4 ... 40. Halaman aktif berlatar aksen, teks putih.

## Perilaku

- Menu sidebar: hover menaikkan kontras, klik pindah halaman, menu aktif mengikuti halaman.
- Kolom cari tabel menyaring baris saat mengetik. Dropdown sortir: Newest, Oldest, Nama A-Z.
- Paginasi mengganti halaman data dan memperbarui teks "Showing data ...".
- Angka statistik dan data tabel dibuat dari data contoh yang mudah diganti.

## Aturan

Status selalu berupa teks, bukan warna saja. Elemen yang bisa diklik minimal 44px di ponsel. Fokus keyboard terlihat jelas (outline aksen). Kontras teks abu pada latar putih tidak boleh di bawah 4.5:1 untuk teks isi. Di layar kecil: rel ikon disembunyikan, sidebar menjadi menu geser, kartu statistik menumpuk vertikal, tabel bisa digeser horizontal. Sediakan tampilan saat data kosong dan saat hasil cari tidak ditemukan.

## Contoh data

Jane Cooper | Microsoft | (225) 555-0118 | jane@microsoft.com | United States | Active
Floyd Miles | Yahoo | (205) 555-0100 | floyd@yahoo.com | Kiribati | Inactive
Ronald Richards | Adobe | (302) 555-0107 | ronald@adobe.com | Israel | Inactive
Marvin McKinney | Tesla | (252) 555-0126 | marvin@tesla.com | Iran | Active
