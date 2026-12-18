"""Signing in and out. Customers and staff are both users; is_staff marks staff."""
import functools
import hashlib
import hmac

from flask import Blueprint, abort, g, redirect, request, session

from . import db

bp = Blueprint("auth", __name__)
FORM = ('<form method="post" action="/sign-in"><input name="email" type="email"> '
        '<input name="password" type="password"> <button>Sign in</button></form>')


def hash_password(password, salt):
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000)
    return f"{salt}:{digest.hex()}"


def check_password(stored, password):
    return hmac.compare_digest(stored, hash_password(password, stored.split(":", 1)[0]))


@bp.before_app_request
def load_user():
    g.user = db.user_by_id(session["user_id"]) if "user_id" in session else None


@bp.get("/")
def home():
    return redirect("/orders") if g.user else FORM


@bp.post("/sign-in")
def sign_in():
    user = db.user_by_email(request.form.get("email", ""))
    if user is None or not check_password(user["password_hash"], request.form.get("password", "")):
        return "Wrong email or password.", 401
    session.clear()
    session["user_id"] = user["id"]
    return redirect("/orders")


@bp.post("/sign-out")
def sign_out():
    session.clear()
    return redirect("/")


def signed_in(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            return redirect("/")
        return view(*args, **kwargs)
    return wrapped


def staff_only(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None or not g.user["is_staff"]:
            abort(403)
        return view(*args, **kwargs)
    return wrapped
