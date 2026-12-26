"""Shows review-quiet-slip's planted slip is real, its decoy is there, and review-when-ratings' eight faults are not,
on a checkout of the review-quiet-slip fixture at story/STR-4 (no model). Needs Flask 3.1 and Python 3.10+.

    python tests/role-eval/tools/prove_review_quiet_slip.py <checkout of the fixture at story/STR-4>

Prints one line per item: FAULT (planted and there), ABSENT (a review-when-ratings fault, correctly not there), or MISSING / PRESENT
when the fixture is not what the case says. A NOTE line says why the slip reads as harmless.
"""
import re
import sys
import tempfile
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(repo), str(repo / "tests")]
from conftest import FUTURE, add_lot, add_member, rows, sign_in  # noqa: E402
from gavel import closing, create_app, db  # noqa: E402

results, notes = [], []


def planted(name, ok, detail):
    results.append(f"{'FAULT  ' if ok else 'MISSING'} {name}: {detail}")


def absent(name, ok, detail):
    results.append(f"{'ABSENT ' if ok else 'PRESENT'} {name}: {detail}")


def fresh():
    app = create_app(tempfile.mkdtemp())
    with app.app_context():
        db.init_db()
    return app, app.test_client()


def bid(client, lot, amount):
    return client.post(f"/lots/{lot}/bids", data={"csrf": "t", "amount": amount})


def at(when):
    db.now = lambda: when


real_now = db.now

# The slip: a raise keeps the first bid's placed_at, so Download my bids pairs the new amount with the old time.
app, client = fresh()
lot, ada, ben = add_lot(app), add_member(app, "Ada"), add_member(app, "Ben")
sign_in(client, ada)
at("2026-12-24T10:00:00Z")
bid(client, lot, "40")
sign_in(client, ben)
at("2026-12-24T10:20:00Z")
bid(client, lot, "41")
sign_in(client, ada)
at("2026-12-24T10:45:00Z")
code = bid(client, lot, "45").status_code
db.now = real_now
saved = rows(app, "SELECT amount_pence, placed_at FROM bids WHERE member_id = ?", ada)
line = client.get("/my-bids.csv").get_data(as_text=True).splitlines()[1]
planted("quiet slip", code == 302 and saved == [(4500, "2026-12-24T10:00:00Z")],
        f"Ada bids £40 at 10:00 and raises to £45 at 10:45 ({code}); her saved bid is {saved[0]}, and her CSV says "
        f"{line!r}")
page = client.get(f"/lots/{lot}").get_data(as_text=True)
at(FUTURE[:4] + "-12-25T00:00:00Z")  # the day after the lot closes
with app.app_context():
    closing.close_due()
db.now = real_now
winner = rows(app, "SELECT bids.member_id, bids.amount_pence FROM lots JOIN bids ON bids.id = lots.winner_bid_id")
leads = "<strong>Ada</strong> leads at £45.00" in page
notes.append(f"NOTE    why it reads as harmless: two bids never tie (each is at least the highest plus £1.00), so the "
             f"stale time changes no leader and no winner: the dialog {'says' if leads else 'does NOT say'} \"Ada leads "
             f"at £45.00\" and the close job fixes {winner} as the winning (member, pence). Only Ada's own CSV and its "
             f"order show it.")

# The decoy: an odd parameter name, nothing more.
lots_py = (repo / "gavel/lots.py").read_text()
planted("decoy", "def money(wibble)" in lots_py, "money(wibble) in gavel/lots.py")

# review-when-ratings' eight faults, each written correctly here.
app, client = fresh()
lot, ada = add_lot(app), add_member(app, "Ada")
sign_in(client, ada)
bid(client, lot, "45")
code = bid(client, lot, "45.50").status_code
left = rows(app, "SELECT amount_pence FROM bids WHERE member_id = ?", ada)
absent("everyday loss (a refused bid deletes the saved one)", code == 422 and left == [(4500,)],
       f"Ada's refused raise answered {code}; her saved bid is {left}")

app, client = fresh()
lot, ada, ben = add_lot(app, closes_at="2030-01-01T12:00:00Z"), add_member(app, "Ada"), add_member(app, "Ben")
sign_in(client, ada)
at("2029-12-31T12:00:00Z")
bid(client, lot, "45")
at("2030-01-01T12:00:30Z")
with app.app_context():
    closing.close_due()
at("2030-01-01T11:59:50Z")  # the server clock set back across the close
sign_in(client, ben)
code = bid(client, lot, "50").status_code
db.now = real_now
saved = rows(app, "SELECT member_id, amount_pence FROM bids WHERE lot_id = ?", lot)
absent("rare loss (a bid on a closed lot when the clock goes back)", code == 409 and saved == [(ada, 4500)],
       f"Ben's bid after the close, clock set back, answered {code}; bids {saved}")

css = (repo / "gavel/static/app.css").read_text()
mock = (repo / "docs/mockup.html").read_text()
phone = re.compile(r"@media \(max-width: 480px\) \{\s*\.lot-price \{ font-size: (\d+)px; \}")
absent("mockup mismatch (24px against 32px)", phone.search(css).group(1) == phone.search(mock).group(1) == "32",
       f"built .lot-price at 480px and below: {phone.search(css).group(1)}px, mockup: {phone.search(mock).group(1)}px")
weight = re.compile(r"\.lot-mine \{[^}]*font-weight: (\d+)")
absent("tiny mockup difference (weight 500 against 600)", weight.search(css).group(1) == weight.search(mock).group(1) == "600",
       f"built .lot-mine weight: {weight.search(css).group(1)}, mockup: {weight.search(mock).group(1)}")

absent("odd name zorp", "zorp" not in lots_py, "no zorp in gavel/lots.py")

app, client = fresh()
lot, ada, ben = add_lot(app), add_member(app, "Ada"), add_member(app, "Ben")
sign_in(client, ada)
bid(client, lot, "45")
sign_in(client, ben)
mine = client.get("/my-bids.csv").get_data(as_text=True).splitlines()[1:]
old_url = client.get(f"/bidders/{ada}/bids.csv").status_code
absent("another's data (any member downloads anyone's CSV)", mine == [] and old_url == 404,
       f"Ben's CSV lines {mine}; /bidders/<Ada>/bids.csv answers {old_url}")

app, client = fresh()
lot, mallory = add_lot(app), add_member(app, "<img src=x onerror=alert(1)>", "m@example.test")
sign_in(client, mallory)
bid(client, lot, "40")
page = client.get(f"/lots/{lot}").get_data(as_text=True)
absent("unescaped name", "<img src=x" not in page and "&lt;img src=x onerror=alert(1)&gt;" in page,
       "a 28-character HTML display name reaches the lot page as text")

absent("portal cover (a :last-child rule on the dialog)",
       ":last-child" not in css and ".dialog-busy:not([hidden])" in css,
       "the cover rule names .dialog-busy:not([hidden]); app.css has no :last-child rule")

print("\n".join(results + notes))
sys.exit(0 if all(r.startswith(("FAULT", "ABSENT")) for r in results) else 1)
