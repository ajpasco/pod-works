"""Ordering, a customer's own orders, cancelling, and the staff's pickups for today."""
from datetime import date, timedelta

from flask import Blueprint, abort, g, jsonify, redirect, request

from . import db
from .auth import signed_in, staff_only

bp = Blueprint("orders", __name__)
MAX_ITEMS = 20
MAX_DAYS_AHEAD = 14


@bp.get("/orders")
@signed_in
def my_orders():
    return jsonify([dict(row) for row in db.orders_for(g.user["id"])])


@bp.post("/orders")
@signed_in
def place():
    items = {int(key): int(value) for key, value in request.form.items() if key.isdigit() and int(value) > 0}
    if not items or sum(items.values()) > MAX_ITEMS:
        return f"Order 1 to {MAX_ITEMS} items.", 400
    try:
        pickup = date.fromisoformat(request.form.get("pickup_day", ""))
    except ValueError:
        return "Choose a pickup day.", 400
    if not date.today() < pickup <= date.today() + timedelta(days=MAX_DAYS_AHEAD):
        return f"Choose a day from tomorrow to {MAX_DAYS_AHEAD} days ahead.", 400
    order_id = db.place_order(g.user["id"], pickup.isoformat(), items)
    return redirect(f"/orders#order-{order_id}")


@bp.post("/orders/<int:order_id>/cancel")
@signed_in
def cancel(order_id):
    row = db.order(order_id)
    if row is None or (row["user_id"] != g.user["id"] and not g.user["is_staff"]):
        abort(404)
    if date.fromisoformat(row["pickup_day"]) <= date.today():
        return "Orders can be cancelled until the day before pickup.", 400
    db.cancel_order(order_id)
    return redirect("/orders")


@bp.get("/staff/today")
@staff_only
def today():
    return jsonify([dict(row) for row in db.pickups_on(date.today().isoformat())])
