# Dashboard development instructions

The user requests ongoing version tracking for dashboard changes.

- The running dashboard is `app.py`. Preserve `wifi sat.capstone` as a legacy
  script unless the user explicitly requests changing it.
- For each future dashboard change, update `CHANGELOG.md` with the date,
  requested behavior, implementation summary, and relevant verification.
- After completing and verifying each requested change, create a focused Git
  commit if a Git author identity is configured. Record reversals as new
  commits; do not rewrite or discard earlier history.
- Do not invent historical commits or backdate changes. The pre-Git history
  is documented retrospectively in `CHANGELOG.md`.
- Never commit `.env`, secrets, `.venv`, caches, or generated local artifacts.
- Push completed commits when a GitHub remote is configured and the user's
  authorization to keep this repository synchronized remains in effect.
