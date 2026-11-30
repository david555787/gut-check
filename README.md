# Gut Check

A Texas Hold'em equity calculator for a hand against one random opponent.

## Run locally

```sh
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) to pick cards and run the calculator. The API is served from the same app at `/api/equity`.

Run the test suite with `pytest`.
