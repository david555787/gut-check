# Gut Check

Gut Check is a Texas Hold'em equity calculator and guessing game for one player against a random opponent. It shows the odds of a hand and helps you see how well your intuition matches them.

## Live demo

[Try Gut Check](https://gut-check.onrender.com) · [Source code](https://github.com/david555787/gut-check)

The demo runs on free hosting, so the first visit after it has been idle may take about a minute to load.

## What it does / How to use it

- **Calculator:** Pick your two hole cards and either no community cards (preflop) or three, four, or five community cards. Adjust the simulation count for preflop or flop if you like, then click **Run equity**. The result shows win, tie, and loss rates plus equity, where a tie counts as half a win. Turn and river results enumerate every possible opponent hand and remaining card; earlier streets use Monte Carlo simulation.
- **Guess game:** Click **New spot**, look at the dealt hand and board, and use the slider to guess your equity against a random hand. Click **Lock in my guess** to reveal the result and your error, then play another spot. The calibration panel tracks your average bias and error, a calibration chart, and results by street.

## Features I'm most proud of

- Exact turn and river calculations alongside Monte Carlo estimates for larger preflop and flop spaces, with the method shown in the result.
- A guessing game that turns individual estimates into a calibration history, so you can see whether you tend to overestimate or underestimate your hands.
- The calculator and game still run without a database; guesses use an in-memory store for that server process.

## Run it locally

From the repository root:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). `DATABASE_URL` is optional for local use. Without it, guesses are kept in memory and disappear when the server restarts.

## How secrets are handled

For local database access, put `DATABASE_URL` in a gitignored `.env` file. On Render, set it in the service's **Environment** settings. The repository contains only `.env.example` without a credential value; the real URL is not committed.

## Tests and CI

The suite contains **121 tests**; all 121 pass when a database is configured. Run it locally with `pytest`. [GitHub Actions](https://github.com/david555787/gut-check/actions) runs the suite on every push (and on pull requests). CI has no database, so the Postgres round-trip test is skipped there (120 pass, 1 skipped).

## How I used AI

I used Codex to help write tests and substantial parts of the frontend, API routes, Monte Carlo code, and database layer. Claude chat helped with brainstorming and planning, and supplied initial drafts of `backend/stats.py` and `backend/service.py` that it explained to me. I wrote the hand evaluator and exact enumeration myself. I configured Neon and Render manually.

## Limitations

- The server does not retain the dealt spot as authoritative state, so a player could submit a fabricated scenario to the guess endpoint.
- The free hosted instance can be slow to wake, and calculating a reveal may take a few seconds.
- The opponent is always assigned a uniformly random hand; the model does not account for betting or opponent ranges.
- Without `DATABASE_URL`, guess history is temporary and is lost when the server restarts.
