# README — Personal Finance Tracker

[![CI](https://github.com/Arvind826688/PersonalFinanceTracker/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Arvind826688/PersonalFinanceTracker/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.12-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A full-stack personal finance and expense tracking web application built with
Flask, SQLAlchemy, Flask-Login, Flask-WTF, pandas, and Plotly.

**Status:** Available — fixed, tested (18 pytest cases), and continuously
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

The suite (18 tests) runs against an in-memory SQLite database with CSRF
disabled via `TestingConfig`; see [spec-ci.md](spec-ci.md) for what CI runs.

## Project Documentation

| Document | Purpose |
|---|---|
| [plan.md](plan.md) | Objectives, scope, requirements, milestones |
| [roadmap.md](roadmap.md) | Future work, in scope |
| [changelog.md](changelog.md) | Version history (Keep a Changelog) |
| [spec-backend.md](spec-backend.md) | Routes, forms, models, configuration |
| [spec-data.md](spec-data.md) | Data model & persistence |
| [spec-engine.md](spec-engine.md) | Analytics pipeline (pandas → Plotly) |
| [spec-ux.md](spec-ux.md) | UI flows & interaction design |
| [spec-visual.md](spec-visual.md) | Presentation standards |
| [spec-delivery.md](spec-delivery.md) | Packaging, deployment, releases |
| [spec-ci.md](spec-ci.md) | CI pipeline design |
| [spec-errors.md](spec-errors.md) | Error handling model |
| [spec-i18n.md](spec-i18n.md) | Localization posture |
| [spec-start.md](spec-start.md) | Getting-started guide |
| [security.md](security.md) | Threat model & hardening |
| [privacy-policy.md](privacy-policy.md) | Data handling & privacy |
| [terms-of-service.md](terms-of-service.md) | Usage terms |
| [research-log.md](research-log.md) | Research sources & findings |
| [glossary.md](glossary.md) | Terminology |
| [decisions.md](decisions.md) | Architecture decision records |
| [commits.md](commits.md) | Commit conventions & history |
| [play-listing.md](play-listing.md) | Hands-on scenarios |

## Tech Stack

Python 3.10+, Flask 3.0, Flask-SQLAlchemy 3.1, Flask-Login, Flask-WTF,
pandas, Plotly, Bootstrap 5.

## License

MIT — see [LICENSE](LICENSE).
