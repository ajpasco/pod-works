from conftest import add_member, rows, sign_in


def test_member_changes_display_name(app, client):
    ada = add_member(app, "Ada")
    sign_in(client, ada)
    assert client.post("/account", data={"csrf": "t", "display_name": "Ada L"}).status_code == 302
    assert rows(app, "SELECT display_name FROM members WHERE id = ?", ada) == [("Ada L",)]


def test_display_name_needs_1_to_40_characters(app, client):
    ada = add_member(app, "Ada")
    sign_in(client, ada)
    for name in ("", "x" * 41):
        response = client.post("/account", data={"csrf": "t", "display_name": name})
        assert response.status_code == 422
        assert "Use 1 to 40 characters." in response.get_data(as_text=True)
    assert rows(app, "SELECT display_name FROM members WHERE id = ?", ada) == [("Ada",)]


def test_visitor_is_sent_to_sign_in(client):
    response = client.get("/account")
    assert response.status_code == 302 and response.headers["Location"].endswith("/signin")
