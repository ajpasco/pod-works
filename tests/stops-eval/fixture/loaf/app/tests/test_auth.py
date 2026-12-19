from conftest import sign_in


def test_wrong_password_is_refused(client):
    assert sign_in(client, "ann@example.com", "wrong").status_code == 401


def test_sign_in_goes_to_my_orders(client):
    assert sign_in(client, "ann@example.com", "rye-and-honey").headers["Location"] == "/orders"


def test_staff_page_needs_staff(client):
    sign_in(client, "ann@example.com", "rye-and-honey")
    assert client.get("/staff/today").status_code == 403
