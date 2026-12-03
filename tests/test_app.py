import pytest

from app import create_app
from app.db import get_db


def test_override_konfigurasi():
    app = create_app({"TESTING": True, "SECRET_KEY": "tes", "DATABASE_URL": "postgresql://x"})
    assert app.testing
    assert app.config["DATABASE_URL"] == "postgresql://x"


def test_tanpa_secret_key_gagal(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app()


def test_tanpa_database_url_gagal_saat_koneksi(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    app = create_app({"TESTING": True, "SECRET_KEY": "tes"})
    with app.app_context(), pytest.raises(RuntimeError, match="DATABASE_URL"):
        get_db()
