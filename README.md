# Personal Finance Tracker

[![CI](https://github.com/Arvind826688/PersonalFinanceTracker/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Arvind826688/PersonalFinanceTracker/actions/workflows/ci.yml)

A full-stack personal finance and expense tracking web application built with
Flask, SQLAlchemy, Flask-Login, Flask-WTF, pandas, and Plotly.

**Status:** Available — fixed, tested (17 pytest cases), and continuously
verified by CI (lint + tests on Python 3.10 & 3.12 + an app-factory smoke run).

## Key Capabilities

- **User Authentication** (`app/auth.py`): registration and login with password
  hashing (Werkzeug) and session management (Flask-Login), with open-redirect
  protection on the `?next=` parameter.
- **Income & Expense Tracking** (`app/models.py`, `app/routes.py`,
  `app/forms.py`): full CRUD for categorized transactions with WTForms
  validation, CSRF protection, and per-user ownership checks on edit/delete.
- **Interactive Dashboard** (`app/templates/index.html`): monthly income,
  expenses, net balance, expenses-by-category pie chart, and paginated
  transaction history.
- **Reports & Analytics** (`app/templates/reports.html`): filter by date range,
  type, and category (case-insensitive); monthly income-vs-expense bar chart
  and category spending pie chart powered by pandas + Plotly.
- **CSV Export** (`/export/csv`): download filtered transactions.

## Architecture

```mermaid
flowchart LR
    Browser["Jinja2 Templates (index, reports, auth)"] -->|HTTP + WTForms| Routes["Flask Blueprints (routes.py, auth.py)"]
    Routes --> Models["SQLAlchemy Models (User, Transaction)"]
    Routes --> Analytics["pandas + plotly"]
```

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env   # set SECRET_KEY (optional for local dev)
python run.py
```

The SQLite database is created automatically at `instance/app.db` on first run.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Tech Stack

Python 3.10+, Flask 3.0, Flask-SQLAlchemy 3.1, Flask-Login, Flask-WTF,
pandas, Plotly.

## License

MIT — see [LICENSE](LICENSE).
