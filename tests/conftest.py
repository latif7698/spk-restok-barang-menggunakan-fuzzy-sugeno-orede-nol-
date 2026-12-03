import os

import pytest

from app import create_app
from app.db import get_db, init_db

# Database khusus tes. ISINYA DIKOSONGKAN setiap tes; jangan arahkan ke database Neon utama.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


@pytest.fixture
def app():
    if not TEST_DATABASE_URL:
        pytest.skip("TEST_DATABASE_URL belum diatur")
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "tes",
        "DATABASE_URL": TEST_DATABASE_URL,
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        init_db()
        get_db().execute("TRUNCATE barang, hasil_fuzzy RESTART IDENTITY")
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sql(app):
    """Jalankan query langsung ke database tes."""
    def jalankan(query, params=()):
        with app.app_context():
            cur = get_db().execute(query, params)
            return cur.fetchall() if cur.description else None
    return jalankan
