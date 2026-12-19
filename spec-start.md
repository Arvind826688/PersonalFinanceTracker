# Spec — Getting Started (spec-start)

Zero to running ledger, then zero to contributing.

## 1. Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.10 – 3.12 | CI-verified; CI matrix is the compatibility contract |
| pip | recent | |
| Browser | any modern | Bootstrap 5 + Plotly via CDN |

Optional: a virtualenv (`python -m venv .venv`) — recommended, not required.

## 2. Install & run

```bash
git clone https://github.com/Arvind826688/PersonalFinanceTracker.git
cd PersonalFinanceTracker
pip install -r requirements.txt
cp .env.example .env   # optional locally; set SECRET_KEY for anything real
python run.py
```

Open http://127.0.0.1:5000 → **Register** → log in → add your first
transaction. SQLite is created automatically at `instance/app.db`
(instance folder is created by the factory if missing).

### .env keys

| Key | Required | Purpose |
|---|---|---|
| `SECRET_KEY` | prod: yes (dev: falls back to a dev default) | signs the session cookie — [security.md](security.md) §3 |
| `SQLALCHEMY_DATABASE_URI` | no | override the default `sqlite:///.../instance/app.db` |

## 3. First 5 minutes tour

1. **Register** — username ≥3 chars, valid email, password ≥6 + confirmation.
2. **Add Transaction** — pick Expense/Income, category (datalist suggestions),
   amount, date (defaults to today), optional notes.
3. **Dashboard** — this-month income/expenses/net cards, category pie, 10-per-
   page history with Edit/Delete (delete asks for confirmation).
4. **Reports** — filter by dates/type/category; charts update from the
   filtered set; "Export Results to CSV" downloads exactly the filtered rows.
5. **Logout** — returns to the public landing (login required again).

## 4. Run the tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

18 tests, in-memory SQLite, CSRF disabled (TestingConfig), one app factory per
test — no fixtures leak state. The same suite plus flake8 and an app-factory
smoke check run in CI ([spec-ci.md](spec-ci.md)).

## 5. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'app'` | commands run outside the repo root | run `python run.py` / `pytest` from the project root |
| Port 5000 already in use | another app/instance running | `flask --app run run -p 5001` or stop the other process |
| Fresh DB but old transactions visible | looking at a different `instance/` path (moved checkout) | check the logged instance path; delete `instance/app.db` to reset |
| CSRF token errors in local testing | form posted without visiting the page first | normal browser flow handles it; in unit tests CSRF is disabled by config |
| Charts blank on Reports | no transactions match the filter | the template shows an explicit "No data available" alert instead |

## 6. Contributor quick-path

1. Read [plan.md](plan.md) §2 (scope) — stay inside it.
2. Check [roadmap.md](roadmap.md) for the current planned items and
   [decisions.md](decisions.md) before architectural changes.
3. Follow [commits.md](commits.md); keep `flake8 app/ tests/ config.py run.py
   --max-line-length=100` clean locally.
4. Any behavior change needs a test in `tests/` — the suite is the spec's
   enforcement arm ([spec-errors.md](spec-errors.md) §6).
