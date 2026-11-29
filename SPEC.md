# SPEC: Gut Check

> Draft v0, 11/29. Items marked **[DECIDE]** are mine to settle and log in `prompt_log.md`.

## 1. One-liner
A Texas Hold'em equity lab with a calibration game: it computes your true winning chances, and tests how well you can estimate them by gut.

## 2. Goals
1. Compute equity (win / tie / lose) for my hand vs. one random opponent, given 0-5 community cards.
2. Validate the simulation: compare Monte Carlo against exact enumeration and show error shrinking like 1/sqrt(n).
3. Calibration game: show a random spot, I guess my equity, the app reveals the truth, stores the guess, and shows how well-calibrated I am over time.
4. Deployed at a public URL, tested, CI green, documented.

## 3. Non-goals (scope guard)
- No multi-opponent pots, no betting/stack simulation, no opponent modeling beyond a uniform random hand.
- No accounts or login (anonymous session id in the browser only).
- No pokerbot code reuse: the hand evaluator is written fresh in this repo.

Stretch (only if core is done): pot-odds mode; opponent range matrix (13x13).

## 4. Features

### 4.1 Equity calculator
- Pick 2 hole cards and 0-5 board cards from a 52-card grid. A card can't be picked twice.
- "Run" returns win%, tie%, lose%, and equity = win + tie/2.
- Mode is chosen automatically: exact enumeration when feasible (river, turn), Monte Carlo otherwise (preflop, flop). User can override the simulation count.

### 4.2 Convergence view
- For a fixed spot, plot |MC estimate - exact| vs. number of simulations (log-log), with the theoretical curve sqrt(p(1-p)/n) overlaid.
- Only available for spots where exact enumeration is feasible (turn/river; flop optional).

### 4.3 Calibration game
- Server generates a random spot (street chosen randomly) and returns it **without** the answer.
- User moves a slider (0-100%) and submits.
- Server computes the true equity (exact when possible, otherwise 50k-sim MC), stores the guess, returns the truth and the error.
- Stats page: mean signed error (over/under-confidence), mean absolute error, Brier score, calibration curve (binned guess vs. mean truth), breakdown by street. Bins with fewer than N guesses are flagged "not enough data" (N = **[DECIDE]**, default 5).
- Baseline comparison (stretch): "rule of 2 and 4" on draw spots.

## 5. Architecture
- **Frontend**: static HTML/JS, Plotly or Chart.js. Calls the API via `fetch`.
- **Backend**: Python 3 + FastAPI. numpy for Monte Carlo.
- **Database**: hosted Postgres (Neon or Supabase free tier). `DATABASE_URL` in env var only.
- **Hosting**: Render (backend, optionally serves the frontend). Free tier sleeps; wake it before demo/oral exam.

```
gut-check/
  backend/
    evaluator.py     # 7-card hand ranking (written by me)
    enumerate.py     # exact enumeration (written by me)
    montecarlo.py    # random simulation
    stats.py         # Brier, calibration bins
    db.py            # Postgres access
    main.py          # FastAPI routes
  frontend/
  tests/
  .github/workflows/test.yml
  SPEC.md  README.md  prompt_log.md  REFLECTION.md  REVIEW.md
```

## 6. API (draft)
| Method | Path | Purpose |
|---|---|---|
| POST | `/api/equity` | body: hole, board, mode, n. Returns win/tie/lose, equity, method used, std error |
| GET | `/api/convergence` | params: hole, board. Returns error-vs-n series + theory curve |
| GET | `/api/scenario` | random spot, no answer |
| POST | `/api/guess` | body: session_id, scenario, guess. Stores row, returns truth and error |
| GET | `/api/stats` | params: session_id. Returns bias, MAE, Brier, calibration bins |

Errors: invalid/duplicate cards -> 400 with a readable message; DB down -> 503 and the UI shows a friendly message (calculator still works without the DB).

## 7. Data model
Table `guesses`: `id`, `session_id`, `created_at`, `hole` (text), `board` (text), `street`, `guess` (real 0-1), `true_equity` (real 0-1), `method` (exact/mc).

## 8. Core logic spec

### 8.1 Hand evaluator (I write this)
- Input: 7 cards. Output: a comparable score (category + tiebreakers) of the best 5-card hand.
- Must handle: wheel straight (A-2-3-4-5 ranks as 5-high), straight flush vs. royal, kickers, two pair with best kicker out of 7, flush using the top 5 of 6-7 suited cards, full house from two trips.
- Ties: identical score means tie (split pot).

### 8.2 Enumeration cost
| Street | Cases | Feasible |
|---|---|---|
| River | C(45,2) = 990 | yes |
| Turn | C(46,2) x 44 = 1,035 x 44 = 45,540 | yes |
| Flop | C(47,2) x C(45,2) = 1,081 x 990 ≈ 1.07M | optional, slower |
| Preflop | ~2.1 billion | no, Monte Carlo only |

### 8.3 Definitions **[DECIDE]**
- Equity = win + tie/2.
- Brier score: I will compute it against **[the true equity / the realized showdown outcome]**. Reason to record in prompt log.
- Calibration bins: 5 bins of width 20%, or 10 bins. **[DECIDE]**

## 9. Tests (4-5, run in CI)
1. Straight flush beats four of a kind; flush beats straight.
2. Wheel (A-2-3-4-5) is a valid straight and loses to 6-high straight.
3. Identical best five cards -> tie.
4. Simulation never deals a duplicate card (and never deals a card already in hole/board).
5. Turn spot: Monte Carlo estimate within 3 standard errors of exact enumeration; plus sanity check AA vs. random preflop is about 85%.

CI: GitHub Actions workflow runs `pytest` on every push; must be green on the final commit.

## 10. Security
- No secrets in git. `.env` is gitignored; `.env.example` lists variable names only.
- `DATABASE_URL` stored as a Render environment variable.
- Validate all inputs server-side.

## 11. Milestones
- **11/29**: repo, SPEC, CI skeleton, evaluator + its tests, river enumeration.
- **11/30**: Monte Carlo, turn enumeration, FastAPI routes, card-picker UI, Postgres connected.
- **12/1**: calibration game + stats charts, convergence chart, error handling, deploy, README / prompt log / REFLECTION, portfolio link.
- **12/2 (daytime)**: record video on the deployed site, verify CI green, incognito-test links, submit the Google form.

## 12. Risks
| Risk | Mitigation |
|---|---|
| Evaluator bugs (wheel, kickers) | Write tests first; cross-check against hand-computed cases |
| Render cold start | Wake the service before video/oral exam |
| DB outage | Calculator works without DB; UI shows a clear message |
| Running out of time | Cut stretch goals first; calibration game core is the priority |
| Can't explain code at oral exam | I write evaluator + enumeration myself; read every AI-written part before committing |

## 13. Process notes
- Log every non-trivial prompt verbatim in `prompt_log.md`, plus which tool did what and which code I wrote or modified.
- Commit after each working feature.
- REFLECTION.md is written entirely by me, no AI.
