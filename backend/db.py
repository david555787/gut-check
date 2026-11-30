"""Store calibration guesses in memory or in Postgres."""

import math
import os
from functools import lru_cache

import psycopg
from dotenv import load_dotenv


load_dotenv()

FIELDS = ("session_id", "hole", "board", "street", "guess", "true_equity", "method")
STREETS = {"preflop", "flop", "turn", "river"}
METHODS = {"exact", "monte_carlo"}

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS guesses (
    id serial PRIMARY KEY,
    session_id text NOT NULL,
    hole text NOT NULL,
    board text NOT NULL,
    street text NOT NULL,
    guess double precision NOT NULL,
    true_equity double precision NOT NULL,
    method text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
)
"""
INSERT_GUESS = """
INSERT INTO guesses (session_id, hole, board, street, guess, true_equity, method)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""
SELECT_GUESSES = """
SELECT session_id, hole, board, street, guess, true_equity, method
FROM guesses WHERE session_id = %s ORDER BY id
"""


def _validate_session_id(session_id):
    if not isinstance(session_id, str) or not session_id.strip() or len(session_id) > 64:
        raise ValueError("session_id must be a nonempty string of at most 64 characters")


def validate_guess(*, session_id, hole, board, street, guess, true_equity, method):
    """Validate and return the fields in storage order."""
    _validate_session_id(session_id)
    if not isinstance(hole, str) or not hole.strip():
        raise ValueError("hole must be a nonempty string")
    if not isinstance(board, str):
        raise ValueError("board must be a string")
    if not isinstance(street, str) or street not in STREETS:
        raise ValueError("street must be preflop, flop, turn, or river")
    for name, value in (("guess", guess), ("true_equity", true_equity)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a number between 0 and 1")
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"{name} must be a number between 0 and 1")
    if not isinstance(method, str) or method not in METHODS:
        raise ValueError("method must be exact or monte_carlo")
    return dict(zip(FIELDS, (session_id, hole, board, street, float(guess), float(true_equity), method)))


class InMemoryStore:
    """Keep guesses for the lifetime of this store object."""

    def __init__(self):
        self._guesses = []

    def add_guess(self, **fields):
        """Append a validated guess."""
        self._guesses.append(validate_guess(**fields))

    def list_guesses(self, session_id):
        """Return this session's guesses in insertion order."""
        _validate_session_id(session_id)
        return [row.copy() for row in self._guesses if row["session_id"] == session_id]


class PostgresStore:
    """Persist guesses in Postgres, opening a connection for each call."""

    def __init__(self, database_url):
        if not isinstance(database_url, str) or not database_url:
            raise ValueError("A database URL is required")
        self._database_url = database_url
        self._table_ready = False

    def _execute(self, query, params, fetch=False):
        """Create the table on first use and retry one connection failure."""
        for attempt in range(2):
            try:
                with psycopg.connect(self._database_url, connect_timeout=10) as connection:
                    with connection.cursor() as cursor:
                        if not self._table_ready:
                            cursor.execute(CREATE_TABLE)
                        cursor.execute(query, params)
                        rows = cursor.fetchall() if fetch else None
                self._table_ready = True
                return rows
            except psycopg.OperationalError:
                if attempt == 1:
                    raise RuntimeError("Database operation failed after retry") from None
            except psycopg.Error:
                raise RuntimeError("Database operation failed") from None

    def add_guess(self, **fields):
        """Insert a validated guess."""
        row = validate_guess(**fields)
        self._execute(INSERT_GUESS, tuple(row[name] for name in FIELDS))

    def list_guesses(self, session_id):
        """Return this session's guesses in insertion order."""
        _validate_session_id(session_id)
        rows = self._execute(SELECT_GUESSES, (session_id,), fetch=True)
        return [dict(zip(FIELDS, row)) for row in rows]


@lru_cache(maxsize=None)
def _store_for_url(database_url):
    return PostgresStore(database_url) if database_url else InMemoryStore()


def get_store():
    """Return a cached store selected by the current DATABASE_URL."""
    return _store_for_url(os.environ.get("DATABASE_URL"))
