import os
from datetime import timedelta, timezone

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError, CSRFProtect

from . import db

csrf = CSRFProtect()

# Asia/Jakarta tetap UTC+7 tanpa DST; offset tetap tidak butuh paket tzdata di Windows
WIB = timezone(timedelta(hours=7))


def waktu_wib(waktu):
    return waktu.astimezone(WIB).strftime("%d-%m-%Y %H:%M WIB")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DATABASE_URL=os.environ.get("DATABASE_URL"),
    )
    if test_config:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"] and not app.config.get("TESTING"):
        raise RuntimeError("SECRET_KEY belum diatur. Salin .env.example menjadi .env lalu isi.")

    csrf.init_app(app)
    db.init_app(app)
    app.add_template_filter(waktu_wib)

    from .routes import barang, prioritas

    app.register_blueprint(prioritas.bp)
    app.register_blueprint(barang.bp)

    @app.errorhandler(CSRFError)
    def csrf_error(e):
        return render_template("error.html", pesan="Sesi formulir kedaluwarsa. Silakan coba lagi."), 400

    @app.errorhandler(404)
    def tidak_ditemukan(e):
        return render_template("error.html", pesan="Halaman atau data tidak ditemukan."), 404

    return app
