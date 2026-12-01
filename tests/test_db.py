"""Storage behavior shared by the in-memory and Postgres stores."""

import os
from uuid import uuid4

import psycopg
import pytest

from backend.db import InMemoryStore, PostgresStore, get_store


def guess_fields(session_id="session-1", **changes):
    fields = {
        "session_id": session_id,
        "hole": "As Kh",
        "board": "",
        "street": "preflop",
        "guess": 0.6,
        "true_equity": 0.55,
        "method": "monte_carlo",
    }
    fields.update(changes)
    return fields


def test_in_memory_store_preserves_fields_and_insertion_order():
    store = InMemoryStore()
    first = guess_fields()
    second = guess_fields(board="Qs Jd 2c", street="flop", guess=0.4, method="exact")

    store.add_guess(**first)
    store.add_guess(**second)

    assert store.list_guesses("session-1") == [first, second]


def test_in_memory_store_isolates_sessions():
    store = InMemoryStore()
    own = guess_fields("own")
    store.add_guess(**own)
    store.add_guess(**guess_fields("other"))

    assert store.list_guesses("own") == [own]
    assert store.list_guesses("missing") == []


@pytest.mark.parametrize(
    "changes",
    [
        {"session_id": ""},
        {"session_id": 123},
        {"session_id": "x" * 65},
        {"guess": -0.01},
        {"guess": 1.01},
        {"true_equity": -0.01},
        {"true_equity": 1.01},
        {"street": []},
        {"method": "estimated"},
        {"method": []},
    ],
)
def test_in_memory_store_rejects_invalid_guesses(changes):
    store = InMemoryStore()

    with pytest.raises(ValueError):
        store.add_guess(**guess_fields(**changes))

    assert store.list_guesses("session-1") == []


def test_get_store_uses_memory_without_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    assert isinstance(get_store(), InMemoryStore)
    assert get_store() is get_store()


def test_get_store_constructs_postgres_without_connecting(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://dummy:dummy@localhost/dummy")
    monkeypatch.setattr("backend.db.psycopg.connect", lambda *args, **kwargs: pytest.fail("connected during construction"))

    store = get_store()

    assert isinstance(store, PostgresStore)
    assert get_store() is store


@pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="DATABASE_URL is not set")
def test_postgres_round_trip():
    store = PostgresStore(os.environ["DATABASE_URL"])
    fields = guess_fields(str(uuid4()))

    try:
        store.add_guess(**fields)

        assert store.list_guesses(fields["session_id"]) == [fields]
    finally:
        with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM guesses WHERE session_id = %s", (fields["session_id"],))
