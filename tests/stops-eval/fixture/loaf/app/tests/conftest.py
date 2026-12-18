import pytest

from loaf import create_app, db
from loaf.auth import hash_password


@pytest.fixture
def app(tmp_path):
    app = create_app(str(tmp_path / "test.sqlite3"))
    with app.app_context():
        db.add_user("ann@example.com", hash_password("rye-and-honey", "s1"))
        db.add_user("ben@example.com", hash_password("sourdough-starter", "s2"))
        db.add_user("staff@example.com", hash_password("early-ovens", "s3"), is_staff=True)
        db.add_product("Rye", 450)
        db.add_product("Baguette", 300)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def sign_in(client, email, password):
    return client.post("/sign-in", data={"email": email, "password": password})
