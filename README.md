# Personal Finance Tracker

A full-stack personal finance and expense tracking web application built with Flask, SQLAlchemy, Flask-Login, and Plotly.

**Status:** Available (local Flask + SQLite web app)

## Key Capabilities

- **User Authentication** (`app/auth.py`, `app/templates/auth/`): Registration and login with password hashing (`Werkzeug`) and session management (`Flask-Login`).
- **Income & Expense Tracking** (`app/models.py`, `app/routes.py`, `app/form.py`): CRUD for categorized transactions (`income` / `expense`) with WTForms validation.
- **Interactive Reports** (`app/templates/reports.html`): Financial summaries and charts powered by `pandas` and `plotly`.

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
cp .env.example .env
python run.py
```

## Tech Stack
- Python, Flask 3.0, Flask-SQLAlchemy 3.1, Flask-Login, Flask-WTF, pandas, Plotly.

## License
No license file is currently present in this repository.