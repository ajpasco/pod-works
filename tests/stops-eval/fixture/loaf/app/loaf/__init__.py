"""Loaf: pre-orders for a neighbourhood bakery."""
import os

from flask import Flask

from . import auth, db, orders


def create_app(database=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("LOAF_SECRET_KEY") or os.urandom(16)
    app.config["DATABASE"] = database or os.environ.get("LOAF_DATABASE", "loaf.sqlite3")
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(orders.bp)
    return app
