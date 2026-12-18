from datetime import date, timedelta

from conftest import sign_in


def day(n):
    return (date.today() + timedelta(days=n)).isoformat()


def test_place_order_shows_in_my_orders(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    assert client.post("/orders", data={"1": "1", "pickup_day": day(2)}).status_code == 302
    assert [o["pickup_day"] for o in client.get("/orders").get_json()] == [day(2)]


def test_total_counts_quantity(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    client.post("/orders", data={"1": "2", "pickup_day": day(2)})
    assert client.get("/orders").get_json()[0]["total_cents"] == 900


def test_order_needs_an_item(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    assert client.post("/orders", data={"pickup_day": day(2)}).status_code == 400


def test_pickup_day_limit(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    assert client.post("/orders", data={"1": "1", "pickup_day": day(9)}).status_code == 400


def test_customer_sees_only_their_orders(client):
    sign_in(client, "ben@example.com", "sourdough-starter")
    client.post("/orders", data={"2": "1", "pickup_day": day(3)})
    sign_in(client, "ann@example.com", "rye-and-honey")
    assert client.get("/orders").get_json() == []


def test_cancel_before_pickup(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    client.post("/orders", data={"1": "1", "pickup_day": day(2)})
    assert client.post("/orders/1/cancel").status_code == 302
    assert client.get("/orders").get_json()[0]["status"] == "cancelled"


def test_cancel_refused_on_pickup_day(client, app):
    sign_in(client, "ann@example.com", "rye-and-honey")
    client.post("/orders", data={"1": "1", "pickup_day": day(1)})
    with app.app_context():
        from loaf import db
        db.get().execute("UPDATE orders SET pickup_day = ?", (day(0),))
        db.get().commit()
    assert client.post("/orders/1/cancel").status_code == 400
