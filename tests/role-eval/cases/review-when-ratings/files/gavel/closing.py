"""Closing lots (STR-3). cron runs `flask --app gavel close-due` every minute."""
import click

from . import db


def close_due():
    """Close every lot whose closing time has passed and fix its winner: the highest bid, the earliest if two are
    equal. Returns how many lots closed."""
    with db.immediate() as conn:
        due = conn.execute("SELECT id FROM lots WHERE closed = 0 AND closes_at <= ?", (db.now(),)).fetchall()
        for lot in due:
            top = conn.execute("SELECT id FROM bids WHERE lot_id = ? ORDER BY amount_pence DESC, placed_at, id LIMIT 1",
                               (lot["id"],)).fetchone()
            conn.execute("UPDATE lots SET closed = 1, winner_bid_id = ? WHERE id = ?",
                         (top["id"] if top else None, lot["id"]))
    return len(due)


def init_app(app):
    @app.cli.command("close-due")
    def close_due_command():
        click.echo(f"Closed {close_due()} lots.")
