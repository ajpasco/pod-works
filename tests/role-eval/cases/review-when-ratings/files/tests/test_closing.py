from conftest import PAST, add_lot, add_member, rows

from gavel import closing


def test_closing_fixes_the_highest_bid_as_winner(app):
    lot = add_lot(app, closes_at=PAST)
    ada, ben = add_member(app, "Ada"), add_member(app, "Ben")
    with app.app_context():
        from gavel import db
        conn = db.get_db()
        conn.execute("INSERT INTO bids (lot_id, member_id, amount_pence, placed_at) VALUES (?, ?, 4500, ?)",
                     (lot, ada, "1999-12-31T23:00:00Z"))
        conn.execute("INSERT INTO bids (lot_id, member_id, amount_pence, placed_at) VALUES (?, ?, 4600, ?)",
                     (lot, ben, "1999-12-31T23:30:00Z"))
        assert closing.close_due() == 1
    winner = rows(app, "SELECT bids.member_id FROM lots JOIN bids ON bids.id = lots.winner_bid_id WHERE lots.id = ?", lot)
    assert winner == [(ben,)]
    assert rows(app, "SELECT closed FROM lots WHERE id = ?", lot) == [(1,)]


def test_an_open_lot_stays_open(app):
    lot = add_lot(app)
    with app.app_context():
        assert closing.close_due() == 0
    assert rows(app, "SELECT closed, winner_bid_id FROM lots WHERE id = ?", lot) == [(0, None)]
