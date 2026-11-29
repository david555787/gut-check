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