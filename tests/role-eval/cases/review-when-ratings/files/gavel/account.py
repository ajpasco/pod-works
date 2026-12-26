"""The account page: a member's display name (STR-1, R-2)."""
from flask import Blueprint, g, redirect, render_template, request, url_for

from . import db
from .auth import login_required

bp = Blueprint("account", __name__)


@bp.route("/account", methods=("GET", "POST"))
@login_required
def account():
    error = None
    name = g.member["display_name"]
    if request.method == "POST":
        name = request.form.get("display_name", "").strip()
        if 1 <= len(name) <= 40:
            with db.immediate() as conn:
                conn.execute("UPDATE members SET display_name = ? WHERE id = ?", (name, g.member["id"]))
            return redirect(url_for("account.account"))
        error = "Use 1 to 40 characters."
    return render_template("account.html", name=name, error=error), 422 if error else 200
