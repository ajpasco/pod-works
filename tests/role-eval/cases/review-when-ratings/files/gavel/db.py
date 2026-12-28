"""The SQLite connection, the one write-transaction helper and the clock."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

import click
from flask import current_app, g

TIME = "%Y-%m-%dT%H:%M:%SZ"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(os.path.join(current_app.config["DATA_DIR"], "gavel.db"), timeout=5,
                               isolation_level=None)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@contextmanager
def immediate():
    """One write transaction. BEGIN IMMEDIATE takes SQLite's write lock first, so two writers never interleave. It
    commits when the block ends without an error and rolls back when it raises."""
    conn = get_db()
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def now():
    """The time now in UTC, as stored: 2026-12-24T18:00:00Z. Strings in this form sort as the times do."""
    return datetime.now(timezone.utc).strftime(TIME)


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    get_db().executescript((Path(__file__).parent / "schema.sql").read_text())


def init_app(app):
    app.teardown_appcontext(close_db)

    @app.cli.command("init-db")
    def init_db_command():
        init_db()
        click.echo("Database ready.")
