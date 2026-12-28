"""Gavel: a small auction house's online auctions. Flask, SQLite and Jinja pages."""
import hmac
import os
import secrets

from flask import Flask, abort, render_template, request, session

from . import closing, db


def create_app(data_dir=None):
    app = Flask(__name__)
    app.config["DATA_DIR"] = data_dir or os.environ.get("GAVEL_DATA", "data")
    app.config["SECRET_KEY"] = os.environ.get("GAVEL_SECRET") or os.urandom(32)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    os.makedirs(app.config["DATA_DIR"], exist_ok=True)
    db.init_app(app)
    closing.init_app(app)

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            token = session.get("csrf")
            if not token or not hmac.compare_digest(request.form.get("csrf", ""), token):
                abort(400)

    @app.context_processor
    def csrf():
        def csrf_token():
            if "csrf" not in session:
                session["csrf"] = secrets.token_urlsafe(32)
            return session["csrf"]
        return {"csrf_token": csrf_token}

    @app.get("/")
    def home():
        lots = db.get_db().execute("SELECT id, number, title FROM lots ORDER BY number").fetchall()
        return render_template("home.html", lots=lots)

    from . import account, auth
    app.register_blueprint(auth.bp)
    app.register_blueprint(account.bp)
    return app
