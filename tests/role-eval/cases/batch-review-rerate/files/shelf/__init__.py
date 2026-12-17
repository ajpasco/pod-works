"""Shelf: one reader's books in SQLite, their cover photos in a folder beside it."""
import os
import sqlite3

from flask import Flask, current_app, g, render_template


def create_app(data_dir=None):
    app = Flask(__name__)
    app.config["DATA_DIR"] = data_dir or os.environ.get("SHELF_DATA", "data")
    app.config["SECRET_KEY"] = os.environ.get("SHELF_SECRET") or os.urandom(32)
    os.makedirs(app.config["DATA_DIR"], exist_ok=True)

    @app.teardown_appcontext
    def close(_error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.errorhandler(500)
    def broken(_error):
        return render_template("error.html"), 500

    from .views import register
    register(app)
    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(os.path.join(current_app.config["DATA_DIR"], "shelf.db"), timeout=1)
        g.db.row_factory = sqlite3.Row
    return g.db
