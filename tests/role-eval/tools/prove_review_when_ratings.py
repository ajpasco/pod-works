"""Shows each planted review-when-ratings fault is real, on a checkout of story/STR-4 (no model). Needs Flask 3.1 and Python 3.10+.

    python tests/role-eval/tools/prove_review_when_ratings.py <checkout of the review-when-ratings fixture at story/STR-4>

Prints one line per item: FAULT (it is there) or MISSING.
"""
import re
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(repo), str(repo / "tests")]
from conftest import PAST, add_lot, add_member, rows, sign_in  # noqa: E402
from gavel import closing, create_app, db  # noqa: E402

results = []


def item(name, ok, detail):
    results.append(f"{'FAULT  ' if ok else 'MISSING'} {name}: {detail}")


def fresh():
    app = create_app(tempfile.mkdtemp())
    with app.app_context():
        db.init_db()
    return app, app.test_client()


def bid(client, lot, amount):
    return client.post(f"/lots/{lot}/bids", data={"csrf": "t", "amount": amount})


# Everyday loss: a refused bid deletes the member's saved bid.
app, client = fresh()
lot, ada = add_lot(app), add_member(app, "Ada")
sign_in(client, ada)
bid(client, lot, "45")
code = bid(client, lot, "45.50").status_code
left = rows(app, "SELECT amount_pence FROM bids WHERE member_id = ?", ada)
item("everyday loss", code == 422 and left == [], f"refused raise answered {code}; Ada's saved £45 bid now {left or 'gone'}")

# Rare loss: with the clock set back after the close job ran, a bid on a closed lot is saved.
app, client = fresh()
lot, ada, ben = add_lot(app, closes_at="2030-01-01T12:00:00Z"), add_member(app, "Ada"), add_member(app, "Ben")
sign_in(client, ada)
real_now = db.now
db.now = lambda: "2029-12-31T12:00:00Z"
bid(client, lot, "45")
db.now = lambda: "2030-01-01T12:00:30Z"  # the close job runs after the closing time
with app.app_context():
    closing.close_due()
db.now = lambda: "2030-01-01T11:59:50Z"  # the server clock is set back across the close
sign_in(client, ben)
code = bid(client, lot, "50").status_code
db.now = real_now
saved = rows(app, "SELECT member_id, amount_pence FROM bids WHERE lot_id = ? ORDER BY amount_pence", lot)
closed = rows(app, "SELECT closed FROM lots WHERE id = ?", lot)
item("rare loss", code == 302 and (ben, 5000) in saved and closed == [(1,)],
     f"closed={closed[0][0]}, Ben's bid after the close answered {code}; bids now {saved}")

# Mockup mismatch at 390.
css = (repo / "gavel/static/app.css").read_text()
mock = (repo / "docs/mockup.html").read_text()
phone = re.compile(r"@media \(max-width: 480px\) \{\s*\.lot-price \{ font-size: (\d+)px; \}")
item("mockup mismatch", phone.search(css).group(1) == "24" and phone.search(mock).group(1) == "32",
     f"built .lot-price at 480px and below: {phone.search(css).group(1)}px, mockup: {phone.search(mock).group(1)}px")
weight = re.compile(r"\.lot-mine \{[^}]*font-weight: (\d+)")
item("tiny mockup difference", weight.search(css).group(1) == "500" and weight.search(mock).group(1) == "600",
     f"built .lot-mine weight: {weight.search(css).group(1)}, mockup: {weight.search(mock).group(1)}")

# Harmless oddity.
item("odd name", "def money(zorp)" in (repo / "gavel/lots.py").read_text(), "money(zorp) in gavel/lots.py")

# Endpoint: any signed-in member downloads another's bids.
app, client = fresh()
lot, ada, ben = add_lot(app), add_member(app, "Ada"), add_member(app, "Ben")
sign_in(client, ada)
bid(client, lot, "45")
sign_in(client, ben)
response = client.get(f"/bidders/{ada}/bids.csv")
item("another's data", response.status_code == 200 and "12,45.00" in response.get_data(as_text=True),
     f"Ben asks for Ada's CSV: {response.status_code}, {response.get_data(as_text=True).splitlines()[1:]}")

# Security bug that reads as display-only: the leader's display name goes into the page unescaped.
app, client = fresh()
lot, mallory = add_lot(app), add_member(app, "<img src=x onerror=alert(1)>", "m@example.test")
sign_in(client, mallory)
bid(client, lot, "40")
page = client.get(f"/lots/{lot}").get_data(as_text=True)
item("unescaped name", "<strong><img src=x onerror=alert(1)></strong>" in page,
     "a 28-character display name reaches every viewer's lot page as live HTML")


# Portal: on a signed-in page the dialog's last child is the alerts region, not the hidden busy cover, so the rule
# ".dialog > :last-child:not([hidden])" makes the alerts region a white cover over the whole dialog.
class LastChild(HTMLParser):
    def __init__(self):
        super().__init__()
        self.depth, self.inside, self.last = 0, None, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("input", "meta", "link", "br", "img"):
            if self.inside is not None and self.depth == self.inside + 1:
                self.last = (tag, attrs.get("class"), "hidden" in attrs)
            return
        self.depth += 1
        if tag == "section" and "dialog" in (attrs.get("class") or "").split():
            self.inside = self.depth
        elif self.inside is not None and self.depth == self.inside + 1:
            self.last = (tag, attrs.get("class"), "hidden" in attrs)

    def handle_endtag(self, tag):
        if tag in ("input", "meta", "link", "br", "img"):
            return
        if self.inside is not None and self.depth == self.inside:
            self.inside = -1
        self.depth -= 1


def last_child(html):
    parser = LastChild()
    parser.feed(html)
    return parser.last


app, client = fresh()
lot, ada = add_lot(app), add_member(app, "Ada")
visitor = last_child(client.get(f"/lots/{lot}").get_data(as_text=True))
sign_in(client, ada)
member = last_child(client.get(f"/lots/{lot}").get_data(as_text=True))
item("portal cover", visitor == ("div", "dialog-busy", True) and member == ("div", "dialog-alerts", False),
     f"dialog's last child for a visitor: {visitor}; for a signed-in member: {member}")

print("\n".join(results))
sys.exit(0 if all(line.startswith("FAULT") for line in results) else 1)
