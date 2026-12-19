"""All of Loaf's SQL (docs/conventions.md, rule 2)."""
import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA = Path(__file__).with_name("schema.sql")


def get():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_app(app):
    app.teardown_appcontext(close)
    with app.app_context():
        get().executescript(SCHEMA.read_text())


def add_user(email, password_hash, is_staff=False):
    get().execute("INSERT INTO users (email, password_hash, is_staff) VALUES (?, ?, ?)", (email, password_hash, int(is_staff)))
    get().commit()


def add_product(name, price_cents):
    get().execute("INSERT INTO products (name, price_cents) VALUES (?, ?)", (name, price_cents))
    get().commit()


def user_by_id(user_id):
    return get().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def user_by_email(email):
    return get().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()


def products():
    return get().execute("SELECT id, name, price_cents FROM products ORDER BY name").fetchall()


def place_order(user_id, pickup_day, items):
    """items maps a product id to its quantity. Returns the new order's id."""
    conn = get()
    prices = {row["id"]: row["price_cents"] for row in products()}
    total = sum(prices[product_id] for product_id in items)
    cur = conn.execute("INSERT INTO orders (user_id, pickup_day, total_cents, status) VALUES (?, ?, ?, 'placed')",
                       (user_id, pickup_day, total))
    for product_id, quantity in items.items():
        conn.execute("INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                     (cur.lastrowid, product_id, quantity))
    conn.commit()
    return cur.lastrowid


def orders_for(user_id):
    return get().execute("SELECT * FROM orders WHERE user_id = ? ORDER BY pickup_day DESC", (user_id,)).fetchall()


def order(order_id):
    return get().execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def cancel_order(order_id):
    get().execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,))
    get().commit()


def pickups_on(day):
    return get().execute("SELECT orders.*, users.email FROM orders JOIN users ON users.id = orders.user_id "
                         "WHERE pickup_day = ? AND status = 'placed' ORDER BY users.email", (day,)).fetchall()
