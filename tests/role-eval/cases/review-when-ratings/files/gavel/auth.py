"""Signing in and out (STR-1)."""
import functools

from flask import Blueprint, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from . import db

bp = Blueprint("auth", __name__)


@bp.before_app_request
def load_member():
    member_id = session.get("member_id")
    g.member = None if member_id is None else db.get_db().execute(
        "SELECT id, email, display_name FROM members WHERE id = ?", (member_id,)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.member is None:
            return redirect(url_for("auth.signin"))
        return view(**kwargs)
    return wrapped


@bp.route("/signin", methods=("GET", "POST"))
def signin():
    error = None
    if request.method == "POST":
        row = db.get_db().execute("SELECT id, password_hash FROM members WHERE email = ?",
                                  (request.form.get("email", "").strip().lower(),)).fetchone()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            session.clear()
            session["member_id"] = row["id"]
            return redirect(url_for("home"))
        error = "That email and password don't match."
    return render_template("signin.html", error=error), 400 if error else 200


@bp.post("/signout")
def signout():
    session.clear()
    return redirect(url_for("home"))
