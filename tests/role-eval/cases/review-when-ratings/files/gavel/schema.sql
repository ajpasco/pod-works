CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    display_name TEXT NOT NULL CHECK (length(display_name) BETWEEN 1 AND 40)
);

CREATE TABLE IF NOT EXISTS lots (
    id INTEGER PRIMARY KEY,
    number INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    start_pence INTEGER NOT NULL CHECK (start_pence > 0),
    closes_at TEXT NOT NULL,
    closed INTEGER NOT NULL DEFAULT 0,
    winner_bid_id INTEGER
);

CREATE TABLE IF NOT EXISTS bids (
    id INTEGER PRIMARY KEY,
    lot_id INTEGER NOT NULL REFERENCES lots (id),
    member_id INTEGER NOT NULL REFERENCES members (id),
    amount_pence INTEGER NOT NULL CHECK (amount_pence > 0),
    placed_at TEXT NOT NULL,
    UNIQUE (lot_id, member_id)
);
