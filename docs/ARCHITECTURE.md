# Arsitektur

```mermaid
flowchart LR
  U[Browser] -->|HTTPS| R[Render: gunicorn + Flask]
  R --> F[Modul fuzzy]
  R -->|psycopg, SSL| N[(Neon PostgreSQL)]
  G[GitHub] -->|auto deploy| R
```

| Lapisan | Lokasi | Tanggung jawab |
|---|---|---|
| Tampilan | `app/templates`, `app/static` | HTML dengan Jinja2 dan Bootstrap |
| Route | `app/routes` | Menerima request, validasi, memanggil fuzzy dan database |
| Logika | `app/fuzzy` | Perhitungan murni, tanpa Flask dan database |
| Data | `app/db.py`, `app/schema.sql` | Koneksi dan skema |

## Keputusan
- Satu aplikasi (monolit) dengan render di server: paling sederhana.
- SQL langsung tanpa ORM: mudah dijelaskan.
- Satu koneksi per request, ditutup setelah request; pooling memakai pooled connection string Neon.
- Database terpisah dari server karena filesystem Render gratis tidak permanen.
