"""Check the selected guess store by running ``python -m scripts.check_db``."""

from uuid import uuid4

from backend.db import get_store


def main():
    """Write and read one isolated test guess."""
    store = get_store()
    print(type(store).__name__)
    fields = {
        "session_id": str(uuid4()),
        "hole": "As Kh",
        "board": "",
        "street": "preflop",
        "guess": 0.5,
        "true_equity": 0.55,
        "method": "monte_carlo",
    }
    store.add_guess(**fields)
    rows = store.list_guesses(fields["session_id"])
    if rows != [fields]:
        raise RuntimeError("Stored guess did not match the guess read back")
    print(rows[0])


if __name__ == "__main__":
    main()
