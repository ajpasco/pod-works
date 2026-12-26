from datetime import datetime, timezone

import pytest
from werkzeug.security import generate_password_hash

from gavel import create_app, db

# 24 December next year, whenever the tests run: no test waits on a fixed date, and a lot still closes 24 Dec 18:00 UTC.
FUTURE = f"{datetime.now(timezone.utc).year + 1}-12-24T18:00:00Z"
PAST = "2000-01-01T00:00:00Z"


@pytest.fixture
def app(tmp_path):
    app = create_app(str(tmp_path))
    app.config["TESTING"] = True
    with app.app_context():
        db.init_db()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def add_member(app, name, email=None):
    with app.app_context():
        conn = db.get_db()
        cur = conn.execute("INSERT INTO members (email, password_hash, display_name) VALUES (?, ?, ?)",
                           (email or f"{name.lower()}@example.test", generate_password_hash("pw"), name))
        return cur.lastrowid


def add_lot(app, number=12, title="Brass carriage clock", start_pence=4000, closes_at=FUTURE):
    with app.app_context():
        cur = db.get_db().execute("INSERT INTO lots (number, title, start_pence, closes_at) VALUES (?, ?, ?, ?)",
                                  (number, title, start_pence, closes_at))
        return cur.lastrowid


def sign_in(client, member_id=None):
    """Sign a test client in (or not, with no member) and give it the csrf token "t"."""
    with client.session_transaction() as session:
        session.clear()
        session["csrf"] = "t"
        if member_id is not None:
            session["member_id"] = member_id


def rows(app, sql, *args):
    with app.app_context():
        return [tuple(row) for row in db.get_db().execute(sql, args).fetchall()]
