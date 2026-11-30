# Prompt Log: Gut Check

## Tools used (and for which job)
- Claude (chat, web/mobile app): brainstorming the idea, scoping, writing SPEC.md draft, planning the steps, and drafting the prompts I give to the coding agent.
- Codex: implementing code in the repo from my prompts.

## Step 1: Project skeleton + CI

**Prompt (verbatim):**

```
I'm building a project called "Gut Check" (a Texas Hold'em equity calculator
plus a calibration game) for a CMU course. The repo is already cloned and I'm
in its root. SPEC.md is already in the repo: read it first for context, but do
NOT modify SPEC.md.

Task: set up the project skeleton, dependency list, a smoke test, and a GitHub
Actions CI workflow. Do NOT write any poker logic, hand evaluator, simulation,
API routes, or frontend yet. I will write the hand evaluator myself later.

Requirements:
1. Create this structure (empty packages are fine, keep files minimal):
   backend/__init__.py
   frontend/.gitkeep
   tests/__init__.py
   tests/test_smoke.py
   requirements.txt
   pytest.ini
   .env.example
   .github/workflows/test.yml
2. requirements.txt: fastapi, uvicorn, numpy, pytest, httpx. Do not pin
   exotic versions; plain package names are fine.
3. pytest.ini: set pythonpath to the repo root and testpaths to tests, so
   `pytest` works from the root.
4. tests/test_smoke.py: one trivial test that imports the `backend` package
   and asserts True, just to prove the pipeline works.
5. .env.example: a single line `DATABASE_URL=` with no value. No real secrets
   anywhere.
6. .gitignore: if one already exists, only append missing entries; otherwise
   create it. It must contain: .env, venv/, __pycache__/, .DS_Store,
   .pytest_cache/
7. .github/workflows/test.yml: runs on every push and pull request. Use
   ubuntu-latest, actions/checkout, actions/setup-python with Python 3.11,
   `pip install -r requirements.txt`, then `pytest`.
8. Do not create README.md, prompt_log.md, or REFLECTION.md. Do not touch
   them if they exist.

Constraints:
- Do not run `git commit` or `git push`. I will review and commit myself.
- Keep everything minimal; no extra files, no extra dependencies.

When finished, run `pytest` locally and show me the output, then list every
file you created or changed.
```

**Result:** Codex created the files; local `pytest` gave "1 passed"; GitHub Actions run on my push is green.
**What I checked / changed myself:**  Read `git diff`, confirmed .gitignore contains .env and venv/, confirmed no files were created beyond what I asked for.
**Commit:** commit message,  "Set up project skeleton, smoke, test, and CI".

## Step 2: Hand evaluator tests, test-driven
**Tool:** Codex (GPT-6 Sol, High)
**Goal:** Write only the tests for the hand evaluator, before any implementation. I will write backend/evaluator.py myself in the next step.

**Prompt (verbatim):**

```
I'm building "Gut Check", a Texas Hold'em equity calculator. The repo is
already set up (see SPEC.md and the existing tests/ folder). I am doing
test-driven development: in this step you write ONLY tests for a hand
evaluator. I will write the evaluator implementation myself in the next step.

Create tests/test_evaluator.py. Do NOT create backend/evaluator.py or any
implementation code. The tests are expected to FAIL right now (ImportError),
and that is correct.

Interface the tests must target (module: backend.evaluator):
- Cards are 2-character strings: rank from "23456789TJQKA" plus suit from
  "cdhs", e.g. "Ah", "Td", "2c".
- evaluate(cards) takes a list of 5 to 7 card strings and returns a tuple.
  Bigger tuple means stronger hand. Equal tuples mean an exact tie (split pot).
  The first element is the category: 8 straight flush (royal flush included),
  7 four of a kind, 6 full house, 5 flush, 4 straight, 3 three of a kind,
  2 two pair, 1 one pair, 0 high card. The tests may rely on result[0] being
  the category and on tuple comparison for ordering, but must NOT depend on any
  other detail of the tuple layout.
- Invalid input raises ValueError: duplicate cards, fewer than 5 or more than 7
  cards, or a malformed card string.

Add a small helper in the test file, e.g. h("Ah Kd 2c ...") that splits a
space-separated string into a list of cards, so the test cases are readable.

Write these tests (pytest, clear names, a one-line comment on each case saying
why the expected result is correct):
1. Category ordering: a straight flush beats four of a kind, four of a kind
   beats a full house, a full house beats a flush, a flush beats a straight.
   Use concrete hands and compare evaluate() results.
2. Wheel straight: A-2-3-4-5 is a straight (category 4) and LOSES to a
   6-high straight (2-3-4-5-6). Also check that A-K-Q-J-T (broadway) beats
   a 6-high straight, and that Q-K-A-2-3 is NOT a straight.
3. Kickers: same pair, different kickers (e.g. A-A-K-5-2 vs A-A-Q-J-T), the
   higher kicker wins. Also test two pair where the kicker decides.
4. Seven-card selection: the best 5 of 7 is chosen. Cases: (a) a hand with two
   three-of-a-kind in 7 cards makes a full house; (b) a hand with three pairs
   uses the two highest pairs and the best remaining kicker; (c) 7 cards with
   6 of one suit makes a flush using the top 5 of that suit.
5. Ties: two 7-card hands whose best five cards are identical (the board plays)
   must compare equal. A different suit alone must never break a tie.
6. Invalid input: duplicate cards, 4 cards, 8 cards, and a bad card string like
   "1h" or "Ax" each raise ValueError.

Constraints:
- pytest only, no new dependencies.
- Every expected result must be correct by standard Texas Hold'em rules.
  Double-check each hand by reasoning it through, and list any case you are
  not 100% sure about at the end instead of guessing.
- Do not run git commit or git push.

When finished, run pytest and show the output (it should fail with an
ImportError, which is expected), then list the files you created.
```

**Result:** Codex created only tests/test_evaluator.py (+118 lines). pytest fails at collection with ModuleNotFoundError for backend.evaluator, as expected. Codex said it had no uncertain cases.
**What I checked / changed myself:** Checked every hand against Hold'em rules.
**Commit:** "Add hand evaluator tests (TDD, expected to fail)" (committed locally, not pushed, because CI would be red until the evaluator exists)

## Step 3: Hand evaluator implementation
**Tool:** none for the code itself. I wrote backend/evaluator.py by hand. 
**Goal:** Make the Step 2 tests pass with an evaluator I fully understand.

**Design I chose:**
- evaluate(cards) returns a tuple (category, tiebreakers...), larger is stronger, equal means tie.
- Count ranks, sort by (count, rank) descending to handle quads / full house / trips / pairs / kickers.
- Flush: take the suit with 5+ cards, use its top 5 ranks. Straight flush: look for a straight only among the flush-suit cards.
- Straight: dedupe ranks, add 1 when an ace is present so A-2-3-4-5 counts, return the highest card of the run.

**AI review (verbatim prompt):**

```
Review backend/evaluator.py for correctness and edge cases against standard
Texas Hold'em rules. Do NOT modify any file. Report: (1) any bug you can
demonstrate with a concrete 5-7 card example, (2) hands the current tests do
not cover that could break it, (3) anything unclear to a reader. Do not
rewrite the code; just list findings with examples.
```

**AI review result (Codex, no files changed):** No demonstrable bugs. All 15 tests passed and it compared 15,000 sampled 5-7 card hands against an independent best-five-card check (it noted that sampling does not prove every hand is correct). It listed these test gaps: (1) best straight flush from seven cards (Ah 2h 3h 4h 5h 6h 9c should be a six-high straight flush, above the wheel), (2) quad kicker tie-breaker (Ah Ad Ac As Kc Kd Kh vs Ah Ad Ac As Qc Qd Qh), (3) a board tie without a royal flush (board Ah Ad Kc Kd Qs, holes 2c 3d vs 4h 5s), (4) malformed card shapes (non-string card, wrong-length string). It also said line 50 (next(...)) relies on the unstated fact that at most one suit can have five cards in a seven-card hand, and that the frequency-first sorting of `grouped` (line 45) takes a moment to connect to the full-house logic.


**Commit:** "Implement hand evaluator (written by me)", pushed along with the Step 2 test commit. CI: green.

## Step 4: Exact enumeration
**Tools:** Codex for the tests only. I wrote backend/enumerate.py myself.
**Goal:** A trustworthy ground truth for equity on the turn and river, to validate Monte Carlo later and to grade the calibration game.

**Design I chose:** exact_equity(hole, board) returns (wins, ties, losses) as integer counts over every (opponent hole, remaining board) combination. River: C(45,2) = 990 cases. Turn: C(46,2) x 44 = 45,540 cases. Flop (~1.07M) and preflop (~2.1B) are left to Monte Carlo. Design choices: precompute my own hand's score once per possible river card, and skip any opponent hand that contains that river card; one shared double loop handles both streets (the river case is a single "no extra card" runout).

**Test prompt (verbatim):**

```
Create tests/test_enumerate.py. Do NOT create backend/enumerate.py or modify any
other file. The tests are expected to FAIL right now (ModuleNotFoundError).

Interface (module: backend.enumerate):
exact_equity(hole, board) -> (wins, ties, losses), three integers counting every
possible (opponent hole cards, remaining board cards) combination, where the
hero is "hole". hole is 2 card strings, board is 4 or 5 card strings, in the
same format as evaluator.py (e.g. "Ah", "Td"). Raises ValueError for duplicate
cards, a hole that is not 2 cards, or a board with fewer than 4 or more than 5
cards.

Write these tests, each with a one-line comment saying why the expected value is
correct:
1. River, unbeatable hand: hole "As Ks", board "Qs Js Ts 2d 3c" gives
   (990, 0, 0). Total is C(45,2)=990.
2. River, board plays for everyone: hole "2c 3d", board "As Ks Qs Js Ts" gives
   (0, 990, 0).
3. Turn, quad aces that cannot be beaten: hole "Ah Ad", board "Ac As 2d 7h"
   gives (45540, 0, 0). Total is C(46,2)*44 = 45540.
4. The three counts always add up to 990 on the river and 45540 on the turn,
   checked on one other realistic spot of your choice per street.
5. Invalid input: duplicate card between hole and board, a 3-card board, a
   6-card board, and a hole with 1 card each raise ValueError.
6. The function does not mutate the lists passed in.

Constraints:
- pytest only. Do not modify backend/evaluator.py or existing tests.
- Verify every expected number by reasoning. List any case you are unsure about
  instead of guessing.
- Do not run git commit or git push.

When finished, run pytest tests/test_enumerate.py and show the output (it should
fail with ModuleNotFoundError, which is expected), then list the files you
created.
```

**What happened:** The test file already contained a few tests that called the function `enumerate_outcomes` (my original name), and Codex added tests that called `exact_equity` (the name I had planned in the prompt), so pytest failed with ImportError. I resolved it by renaming my function to `exact_equity` everywhere so there is one name. [Say whether you chose this or something else, and why.]
**What I checked by hand:** royal flush on the river = 990 wins, board royal flush = 990 ties, quad aces on the turn = 45,540 wins, and totals add up to 990 / 45,540 on other spots. [Edit to what you actually checked.]
**What I wrote myself:** all of backend/enumerate.py. [Bugs you hit and how you fixed them, if any.]
**Commit:** "Add exact enumeration for river and turn". CI: green.

## Step 5: Monte Carlo simulation + stats helpers (11/29)
**Tools:** Codex for the tests and for backend/montecarlo.py. Claude (chat) for backend/stats.py: I could not write it from scratch, so I asked Claude to write it and explain it line by line.
**Goal:** Estimate equity on any street. Preflop (about 2.1 billion cases) and flop (about 1.07 million) are too large to enumerate, so they need sampling. Exact enumeration from Step 4 is the ground truth to validate it.

**Design decisions:**
- Use Python's random module (random.Random(seed)) instead of numpy, which SPEC.md had planned. Reason: my evaluator is pure Python and called once per hand, so numpy vectorization would not help.
- Same seed gives the same result, so the tests are deterministic.
- Sample the opponent's two cards and the missing board cards together, without replacement, so a duplicate card is impossible.
- equity = (wins + ties/2) / total, because a tie splits the pot. standard error = sqrt(p(1-p)/n).
- TDD again: tests first (they failed with ModuleNotFoundError), then the implementation.

**Test prompt (verbatim):**

```
I'm building "Gut Check", a Texas Hold'em equity calculator. backend/evaluator.py
(evaluate(cards) -> tuple, bigger is stronger, equal means tie) and
backend/enumerate.py (exact_equity(hole, board) -> (wins, ties, losses)) already
exist and pass their tests. In this step you write ONLY tests for Monte Carlo
simulation and for two small stats helpers. I will write backend/stats.py myself,
and a later prompt will implement backend/montecarlo.py. Do NOT create or modify
any file under backend/. Do not modify existing tests.

Create tests/test_montecarlo.py and tests/test_stats.py. They are expected to
FAIL right now (ModuleNotFoundError).

Interface:
backend.montecarlo.simulate(hole, board, n, seed=None) -> (wins, ties, losses)
  - hole: 2 card strings; board: 0 to 5 card strings; n: number of simulations
    (positive int). Cards use the same format as evaluator.py ("Ah", "Td").
  - Each simulation draws one random opponent hand (2 cards) and any missing
    board cards, without replacement, from the cards not already known.
  - Uses random.Random(seed) so the same seed gives identical results.
  - Raises ValueError for: duplicate cards, a hole that is not 2 cards, a board
    longer than 5 cards, n <= 0, or an invalid card string. A board of 0 to 5
    cards is allowed.
backend.stats.equity_from_counts(wins, ties, losses) -> float
  = (wins + ties/2) / (wins + ties + losses)
backend.stats.standard_error(p, n) -> float
  = sqrt(p * (1 - p) / n)

Tests for tests/test_montecarlo.py (clear names, one-line comment each saying
why the expected value is correct):
1. Counts sum to n for a preflop, a flop, a turn and a river spot.
2. Same seed gives identical output; two different seeds give different output
   on a preflop spot with n=2000 (assert they are not equal).
3. No duplicate cards are ever dealt: use monkeypatch to wrap
   backend.montecarlo.evaluate so it records every card list it receives, run
   simulate on a flop spot with n=300, and assert that every recorded list has
   7 distinct cards and contains all three known board cards. (The module must
   call evaluate by that name.)
4. Agreement with exact enumeration on the turn: hole "Ah Kh", board
   "Qh Jd 2c 7s", n=20000, seed=1. Compute exact equity with
   backend.enumerate.exact_equity and Monte Carlo equity with equity_from_counts,
   and assert abs(difference) < 4 * standard_error(exact_equity_value, 20000).
5. Sanity check preflop: hole "As Ah", board [], n=20000, seed=2 gives equity
   within 0.02 of 0.852.
6. A river spot where hero has the nuts, hole "As Ks", board
   "Qs Js Ts 2d 3c", n=500, seed=3 gives (500, 0, 0).
7. Invalid input raises ValueError: duplicate cards between hole and board,
   n=0, n=-5, a 1-card hole, a 6-card board, a bad card string "Ax".

Tests for tests/test_stats.py:
1. equity_from_counts(3, 2, 5) == 0.4 (ties count as half a win).
2. equity_from_counts(10, 0, 0) == 1.0 and equity_from_counts(0, 0, 10) == 0.0.
3. standard_error(0.5, 2000) is approximately 0.01118 (use pytest.approx with
   abs=1e-4); standard_error(0.0, 100) == 0.0.
4. equity_from_counts with all three counts zero raises ValueError.

Constraints:
- pytest only; no new dependencies. Tests must be deterministic (always use
  seeds) and the new test files should run in under 10 seconds.
- Verify every expected value by reasoning. List any case you are unsure about
  instead of guessing.
- Do not run git commit or git push.

When finished, run pytest tests/test_montecarlo.py tests/test_stats.py, show the
output (ModuleNotFoundError is expected), and list the files you created.
```

**Implementation prompt for montecarlo.py (verbatim):**

```
Now implement backend/montecarlo.py so that tests/test_montecarlo.py passes.
Do NOT modify any test file, backend/evaluator.py, backend/enumerate.py or
backend/stats.py.

Requirements:
- simulate(hole, board, n, seed=None) -> (wins, ties, losses) exactly as the
  tests describe. Use random.Random(seed). Import evaluate with
  `from backend.evaluator import evaluate` and call it as evaluate(...) so the
  tests can monkeypatch it.
- Validate input the same way backend/enumerate.py does. Read it and reuse its
  DECK constant by importing it; do not copy-paste the validation logic, and do
  not modify enumerate.py. A board of 0 to 5 cards is allowed here.
- Per simulation: sample (2 + number of missing board cards) cards from the
  remaining deck without replacement with rng.sample, split them into opponent
  hole and runout, evaluate both 7-card hands, and count win/tie/loss.
- Keep it plain and readable: short functions, a docstring explaining the
  sampling, no numpy, no threads, no premature optimization.

When finished, run the full test suite with pytest and show the output. Do not
run git commit or git push.
```

**backend/stats.py (not written by me from scratch):** I asked Claude (chat) to write it and teach it. I typed it in and ran tests/test_stats.py plus manual checks (equity_from_counts(3, 2, 5) = 0.4; standard_error(0.5, 2000) is about 0.01118, and with n=8000 it is about half of that). What I learned: ties count as half a win because the pot is split; total == 0 raises ValueError to avoid dividing by zero; the error is largest at p = 0.5 and shrinks with the square root of n, so 4x the simulations halves the error. [Edit to what you actually understood.]

**What I checked:** I read the expected values in the tests by reasoning. The turn test compares Monte Carlo against my own exact enumeration within 4 standard errors (not an arbitrary tolerance), and the AA preflop test is about 85%. I read backend/montecarlo.py and can explain the sampling: [one or two sentences in your own words, e.g. why the opponent's two cards and the missing board cards are drawn together with rng.sample, which makes duplicates impossible].
**Bugs / surprises:** None
**Result:** full suite 58 passed in 2.42s, pushed as commit bc2ed20 ("Add Monte Carlo simulation").
**CI:** green, confirm on the GitHub Actions page.
**Commits:** tests commit (TDD, expected to fail), "Add equity and standard error helpers", "Add Monte Carlo simulation".

## Step 6: Service layer + FastAPI endpoint (11/29)
**Tools:** Codex for the tests and for backend/main.py. Claude (chat) for backend/service.py: I asked Claude to write it and explain it line by line.
**Goal:** Expose equity as a JSON API for the frontend, with one place (service.py) deciding between exact enumeration and Monte Carlo.

**Design decisions:**
- Boards of 0, 3, 4 or 5 cards only; 1 or 2 cards is not a real street and raises ValueError.
- Exact enumeration on turn/river (it is the ground truth, with zero sampling error); Monte Carlo on preflop/flop (too many cases to enumerate).
- n limited to 1..100000 in the API so one request cannot hog the server.
- Invalid input returns HTTP 400 with a readable message; a missing field returns FastAPI's default 422.
- Service logic is separate from the HTTP layer so the calibration game can reuse it.

**Test prompt (verbatim):**

```
I'm building "Gut Check", a Texas Hold'em equity calculator. These modules
already exist and pass their tests: backend/evaluator.py, backend/enumerate.py
(exact_equity(hole, board) -> (wins, ties, losses)), backend/montecarlo.py
(simulate(hole, board, n, seed=None) -> (wins, ties, losses)), and
backend/stats.py (equity_from_counts, standard_error). In this step you write
ONLY tests. I will write backend/service.py myself, and a later prompt will
implement backend/main.py. Do NOT create or modify any file under backend/. Do
not modify existing tests.

Create tests/test_service.py and tests/test_api.py. They are expected to FAIL
right now (ModuleNotFoundError).

Interface:
backend.service.compute_equity(hole, board, n=20000, seed=None) -> dict
  - If len(board) is 4 or 5: use exact enumeration, method "exact".
  - If len(board) is 0 or 3: use Monte Carlo with n simulations, method
    "monte_carlo".
  - If len(board) is 1 or 2: raise ValueError (not a real poker street).
  - Returns a dict with keys: wins, ties, losses, total, equity, method,
    std_error. equity = equity_from_counts(...). std_error is 0.0 for exact and
    standard_error(equity, total) for Monte Carlo.
  - Invalid cards, duplicates and bad n raise ValueError (from the functions it
    calls).
backend.main.app is a FastAPI app with:
  - GET /api/health -> 200 {"status": "ok"}
  - POST /api/equity with JSON body {"hole": [...], "board": [...],
    "n": 20000, "seed": null}. "board", "n" and "seed" are optional (defaults:
    [], 20000, null). Returns the same dict as compute_equity with 200.
  - Any ValueError, or n outside 1..100000, returns HTTP 400 with JSON
    {"detail": "<readable message string>"}.
  - A body missing "hole" returns FastAPI's default 422.

Tests for tests/test_service.py (clear names, a one-line comment on each
saying why the expected value is correct):
1. River nuts: hole ["As","Ks"], board ["Qs","Js","Ts","2d","3c"] gives method
   "exact", wins 990, ties 0, losses 0, total 990, equity 1.0, std_error 0.0.
2. Turn uses exact enumeration: hole ["Ah","Kh"], board ["Qh","Jd","2c","7s"]
   gives method "exact" and total 45540.
3. Preflop uses Monte Carlo: hole ["As","Ah"], board [], n=2000, seed=1 gives
   method "monte_carlo", total 2000, 0 < equity < 1, std_error > 0.
4. Flop uses Monte Carlo: hole ["As","Ah"], board ["Kd","7c","2h"], n=2000,
   seed=1 gives method "monte_carlo" and total 2000.
5. A board of 1 card and a board of 2 cards each raise ValueError.
6. Same seed gives identical results on a preflop spot.

Tests for tests/test_api.py (use fastapi.testclient.TestClient; httpx is already
installed):
1. GET /api/health returns 200 and {"status": "ok"}.
2. POST /api/equity with the river nuts spot returns 200, method "exact",
   equity 1.0.
3. POST with an invalid card ("Ax") returns 400 and detail is a non-empty
   string.
4. POST with a duplicate card between hole and board returns 400.
5. POST with n=0 and POST with n=1000000 each return 400.
6. POST with a board of 2 cards returns 400.
7. POST with the "hole" field missing returns 422.

Constraints:
- pytest only; no new dependencies. Deterministic (use seeds); the new files
  should run in under 10 seconds total.
- Verify every expected value by reasoning. List any case you are unsure about
  instead of guessing.
- Do not run git commit or git push.

When finished, run pytest tests/test_service.py tests/test_api.py, show the
output (ModuleNotFoundError is expected), and list the files you created.
```

**backend/service.py (not written by me from scratch):** I asked Claude (chat) to write it and teach it. I typed it in and ran tests/test_service.py plus manual checks (river nuts gives 990 wins and equity 1.0 with method exact; preflop AA with n=2000 gives equity near 0.85 with method monte_carlo; a 2-card board raises ValueError). What I learned: [in your own words: why 1-2 card boards are rejected in the service layer, why turn/river use exact enumeration but flop/preflop cannot, why exact enumeration has zero standard error, and why the street logic lives in service.py instead of the HTTP layer].

**Implementation prompt for main.py (verbatim):**

```
Now implement backend/main.py (a FastAPI app) so that tests/test_api.py passes.
Do NOT modify any test file or any other file under backend/.

Requirements:
- app = FastAPI(title="Gut Check").
- GET /api/health returns {"status": "ok"}.
- POST /api/equity takes a Pydantic model with: hole (list of str), board
  (list of str, default []), n (int, default 20000), seed (optional int,
  default None). It calls backend.service.compute_equity and returns its dict.
- If n is outside 1..100000, return HTTP 400 with a readable detail message.
- Catch ValueError from compute_equity and return HTTP 400 with
  {"detail": str(error)}. Do not catch other exceptions.
- Use plain def endpoints (not async), since the computation is CPU-bound.
- Keep it short and readable: no CORS, no database, no static files yet.
- Do not add new dependencies; uvicorn is already in requirements.txt.

When finished, run the full pytest suite and show the output. Also start the
server with `uvicorn backend.main:app` and verify with curl that
GET /api/health works and POST /api/equity works for the river nuts spot, then
stop the server. Do not run git commit or git push.
```
## Step 7: Frontend, card picker and equity display (11/30)
**Tools:** Codex for the frontend and the static mount.
**Goal:** A page where I click cards, press Run, and see win / tie / lose and equity from my own API. This completes the frontend-backend communication requirement.

**Design decisions:**
- Plain HTML/CSS/vanilla JS served by the same FastAPI app (StaticFiles mounted at "/" after the API routes). Same origin, so no CORS, and one deployment on Render.
- The Run button is only enabled for a legal board size (0, 3, 4 or 5 cards), mirroring the server's validation. The server still validates, because I should not trust the client.
- Margin of error is 1.96 x standard error (95%), shown for Monte Carlo results only. Exact enumeration has no sampling error.
- State logic lives in small pure functions in frontend/state.js, separate from the DOM code in frontend/app.js.

**Prompt (verbatim):**

```
I'm building "Gut Check", a Texas Hold'em equity calculator. The backend is a
FastAPI app in backend/main.py with GET /api/health and POST /api/equity (body:
{"hole": [2 cards], "board": [0,3,4 or 5 cards], "n": 20000, "seed": null}; it
returns {wins, ties, losses, total, equity, method, std_error}, where method is
"exact" or "monte_carlo"; errors return HTTP 400 with {"detail": "..."}).
Cards are 2-character strings: rank from "23456789TJQKA" plus suit from "cdhs",
e.g. "As", "Td".

Task: add a frontend served by the same FastAPI app. Follow this order.

Step A (test first): create tests/test_static.py with two tests using
fastapi.testclient.TestClient:
  1. GET / returns 200, HTML content type, and the text "Gut Check".
  2. GET /api/health still returns {"status": "ok"} (the static mount must not
     shadow the API routes).
Run pytest and show that test 1 fails.

Step B (backend change, minimal): in backend/main.py, mount the frontend/
directory with StaticFiles(directory=..., html=True) at "/", registered AFTER
all API routes. Resolve the directory with pathlib relative to main.py (parent
of backend/) so it works from any working directory. Do not change anything
else in backend/ and do not modify existing tests.

Step C (frontend, plain HTML + CSS + vanilla JS, no build step, no frameworks,
no CDN or external requests): create frontend/index.html, frontend/style.css,
frontend/app.js.

Requirements:
- Layout: title "Gut Check", a one-line subtitle, then two labelled slot areas:
  "Your hand (2 cards)" and "Board (0, 3, 4 or 5 cards)". Below, a 52-card grid:
  4 rows by suit (spades, hearts, diamonds, clubs) and 13 columns (A K Q J T 9 8
  7 6 5 4 3 2). Hearts and diamonds are shown in red.
- Selecting: clicking a card fills the hand first (up to 2), then the board (up
  to 5). Clicking a selected card removes it. A card can never be selected twice
  and cannot be picked once hand + board hold 7 cards. Selected cards are
  visually distinct in the grid and shown in the slot areas.
- Run button: enabled only when the hand has 2 cards and the board has 0, 3, 4
  or 5 cards. Otherwise show a short hint (for example "Board needs 0, 3, 4 or
  5 cards"). Also a Reset button, and a number input for the simulation count n
  (default 20000, min 1000, max 100000) with a note that it only matters
  for preflop and flop.
- On Run: fetch POST "/api/equity" (relative URL) with JSON. While waiting,
  disable the button and show "Calculating...".
- Results: a stacked horizontal bar (win / tie / lose) with percentages, the
  equity as a percentage (equity = win + tie/2), and a line explaining the
  method: for "exact", "Exact enumeration of all <total> cases"; for
  "monte_carlo", "Monte Carlo, <total> simulations, margin of error about
  +/-<1.96*std_error as a percentage with one decimal> (95%)".
- Errors: if the response is not ok, show the "detail" text from the JSON in a
  visible error box. If fetch itself fails, show "Could not reach the server.
  Please try again." Never leave the button stuck disabled.
- Always insert server data with textContent, never innerHTML.
- Accessibility: card buttons are real <button> elements with an aria-label such
  as "Ace of spades", and visible keyboard focus.
- Responsive: usable at 375px wide; the card grid may shrink but must not
  overflow the page.
- Code structure in app.js: keep state in one object and write small pure
  functions with a short comment each: toggleCard(state, card) -> new state,
  canRun(state) -> {ok, hint}, formatResult(result) -> plain object of display
  strings. DOM code should be separate from these functions. Keep app.js under
  about 250 lines and easy to read.

Constraints:
- Do not modify existing tests or any backend file other than backend/main.py.
- Do not add dependencies.
- Do not run git commit or git push.

When finished: run the full pytest suite and show the output; start the server
with uvicorn backend.main:app and verify with curl that GET / returns the HTML
and POST /api/equity still works, then stop the server; list every file you
created or changed.
```

**What went wrong / surprises:**
- My prompt said "Do not run git commit or git push", but Codex made a local commit anyway (70b5dde) and then tried to push. Its own approval check rejected the push, so I ran git push myself after reviewing the commit. This is a case of the agent not following an explicit constraint.
- When I first opened frontend/index.html by double-clicking it (a file:// URL), the page was unstyled and the buttons could not reach the API. It has to be opened through the server at http://127.0.0.1:8000.
- Codex reported it found and fixed a mobile layout overflow during its own narrow-width check.

**What I checked in the browser:**
- AsKs with board QsJsTs2d3c: 100% equity, exact enumeration, 990 cases.
- AA preflop: 85.4% with a +/-0.5% margin of error (Monte Carlo, 20,000 simulations), consistent with the known value of about 85%.
- A 1-card or 2-card board disables Run and shows a hint; stopping the server and clicking Run shows a friendly error, and the button recovers.
- A-K on a river board Q-J-10-3-2 (a broadway straight): 99.5% equity with 0.9% ties. I checked this by hand: the only opponent hands that tie are those holding A-K (3 aces x 3 kings = 9 combinations), and 9 / 990 = 0.9%.
**Tests:** 77 passed locally (Codex's report, and my own pytest run). **Commit:** 70b5dde "Add frontend: card picker and equity display". CI: green.

## Step 7b: Show the ten as "10" (11/30)
**Why:** Internally the ten is "T" so every card is exactly two characters ("Ts"), but "T" looks odd on screen. I wanted to change only what the user sees, not the codes used by the API, the evaluator and the tests.
**Tool:** Codex.

**Prompt (verbatim):**

```
In the Gut Check frontend, the card grid and card slots show the ten as "T"
(for example "T♠"). Change the DISPLAY ONLY so the ten shows as "10". The
internal card codes must stay exactly as they are ("Ts", "Th", "Td", "Tc"),
because the API, backend/evaluator.py and the tests all depend on the
2-character format.

Requirements:
- Everywhere a card is displayed to the user (the 52-card grid, the hand slots,
  the board slots, aria-labels, tooltips, any result or hint text), show the
  rank "10" instead of "T". Spoken names must read "Ten of spades", etc.
- Do it in one place: add a small pure function in frontend/state.js (for
  example displayRank(rank) that returns "10" for "T" and the rank unchanged
  otherwise) and use it wherever ranks are rendered. Do not scatter string
  replacements around the DOM code.
- Do not change what is sent to POST /api/equity: the request body must still
  contain codes like "Ts".
- Check the layout: "10" is two characters wide, so make sure cards in the grid
  and the slots still look aligned and nothing overflows at 375px width and at
  desktop width.
- Do not modify any file under backend/ or any existing test. Do not add
  dependencies.
- Do not run git commit or git push.

When finished: run the full pytest suite and show the output; start the server
with uvicorn backend.main:app, open the page and verify that the grid shows
"10♠ 10♥ 10♦ 10♣", that selecting a ten and running an equity request still
works (for example hole As Ks with board Qs Js Ts 2d 3c must still give 100%
exact), and that the page still looks right at narrow width. List every file you
changed.
```

**Files changed:** frontend/app.js, frontend/state.js, frontend/style.css.
**Check:** The grid shows 10 on all four suits and the layout stays aligned. A hand with a ten (A-K vs Q-J-10-3-2) still computes correctly, so the internal codes were not broken. The deployed site shows "10" too.
**Commit:** "Show the ten as 10 in the UI (internal code stays T)". CI: green.

## Step 8: Deploy to Render (11/30)
**Tools:** Render dashboard (manual setup, no agent).
**Settings:** Web service from the main branch of my GitHub repo, Python 3, region Oregon, free instance (0.1 CPU, 512 MB). Build command: `pip install -r requirements.txt`. Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`. Environment variable PYTHON_VERSION=3.11.9 so the server matches CI (my laptop runs Python 3.12).
**Live URL:** https://gut-check.onrender.com
**Deploy result:** Deploy succeeded in 1m 4s from commit 4082fc9, and the logs show "Your service is live".
**What I checked on the live site:**
- /api/health returns {"status":"ok"}.
- The page loads with the "10" display.
- AsKs vs QsJsTs2d3c: 100% exact enumeration over 990 cases.
- AA preflop with 20,000 simulations takes about 5 seconds on the free instance (my laptop takes about 1-2 seconds), which I judged acceptable, so I kept 20,000 as the default instead of lowering it.
- It also opens in an incognito window.
**Things to remember:** Render's free instance spins down after inactivity and the first request can take 50 seconds or more. Before recording the demo video and before the oral exam, I will open the site once to wake it up.
**Problems and fixes:** None.