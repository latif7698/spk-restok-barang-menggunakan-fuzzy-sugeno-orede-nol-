"""Koneksi PostgreSQL: satu koneksi per request, ditutup saat request selesai."""
import click
import psycopg
from flask import current_app, g
from psycopg.rows import dict_row


def get_db():
    if "db" not in g:
        url = current_app.config.get("DATABASE_URL")
        if not url:
            raise RuntimeError("DATABASE_URL belum diatur. Isi di file .env atau environment.")
        # autocommit: tiap query langsung tersimpan; tulis banyak baris pakai `with db.transaction():`
        # prepare_threshold=None: pooled connection Neon (PgBouncer) tidak cocok dengan prepared statement
        g.db = psycopg.connect(url, autocommit=True, row_factory=dict_row, prepare_threshold=None)
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with current_app.open_resource("schema.sql") as f:
        sql = f.read().decode("utf-8")
    db = get_db()
    with db.transaction():
        db.execute(sql)


@click.command("init-db")
def init_db_command():
    """Buat tabel jika belum ada. Data yang sudah ada tidak dihapus."""
    init_db()
    click.echo("Database siap.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
