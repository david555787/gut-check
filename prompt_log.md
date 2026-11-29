# Prompt Log: Gut Check

## Tools used (and for which job)
- Claude (chat, web/mobile app): brainstorming the idea, scoping, writing SPEC.md draft, planning the steps, and drafting the prompts I give to the coding agent.
- Codex: implementing code in the repo from my prompts.

## Step 1: Project skeleton + CI (11/29)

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

## Step 2: Hand evaluator tests, test-driven (11/29)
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

## Step 3: Hand evaluator implementation (11/29)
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


**Commit:** "Implement hand evaluator (written by me)", pushed along with the Step 2 test commit. CI: [green/red, and what you did if red].