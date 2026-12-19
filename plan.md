# PFT — Project Plan

**PersonalFinanceTracker** — a full-stack personal finance and expense
tracking web application built with Flask, SQLAlchemy, Flask-Login,
Flask-WTF, pandas, and Plotly.

> Status: **Implemented & verified** — 18 pytest cases green on Python
> 3.10/3.12, CI (lint + tests + app-factory smoke) passing on every push.
> See [roadmap.md](roadmap.md) for future work and
> [decisions.md](decisions.md) for architectural reasoning.

---

## 1. Objectives

1. **Give an individual a private, simple ledger**: register, log in, record
   income and expenses with categories, and see where money goes.
2. **Make the month legible at a glance**: dashboard with monthly income,
   expenses, net balance, category breakdown chart, and paginated history.
3. **Support analysis**: filterable reports (date range, type, category) with
   charts and CSV export of any filtered view.
4. **Be a Flask reference implementation**: application factory, blueprints,
   WTForms validation, per-user data isolation — done conventionally so the
   code teaches as well as serves.

## 2. Scope

### In scope
- User authentication: registration, login, logout, remember-me; password
  hashing (Werkzeug); CSRF-protected forms (Flask-WTF); open-redirect-safe
  `?next=` handling.
- Transaction CRUD: create, edit, delete categorized income/expense entries
  with notes; ownership enforced on every read/write.
- Dashboard: current-month income/expenses/net, expenses-by-category pie,
  paginated transaction table.
- Reports: filter by start/end date, type, category (case-insensitive);
  monthly income-vs-expense bar chart; category spending pie; CSV export of
  the filtered set.
- SQLite persistence via SQLAlchemy (auto-created at `instance/app.db`);
  in-memory SQLite for tests.

### Out of scope (explicitly)
- **Multi-user sharing / households** — the model is one owner per
  transaction, no shared ledgers.
- **Bank account sync / aggregation** — no external financial APIs.
- **Budgets, alerts, recurring transactions, notifications** — not declared
  by the original scope; any of these would be a scope revision (see
  [decisions.md](decisions.md) ADR-PFT-1).
- **Multi-currency support** — single implicit currency ($ presentation).
- **Mobile app / public hosting story** — local Flask app by design.

## 3. Functional requirements (as implemented)

| # | Requirement | Status | Verified by |
|---|---|---|---|
| FR-1 | Registration with uniqueness + password confirmation | Implemented | `tests/test_auth.py::test_register_creates_user`, `test_register_rejects_duplicate_username` |
| FR-2 | Login with hashed-password check; wrong credentials rejected | Implemented | `test_login_success_and_logout`, `test_login_wrong_password`, `test_login_unknown_user` |
| FR-3 | `?next=` redirect is relative-only (no open redirect) | Implemented | code path `_safe_next_page` in `app/auth.py`; see [security.md](security.md) §4 |
| FR-4 | All ledger pages require login | Implemented | `test_dashboard_requires_login` + `@login_required` decorators |
| FR-5 | Add transaction (type/category/amount/date/notes) | Implemented | `tests/test_transactions.py::test_add_transaction` |
| FR-6 | Edit transaction; category normalized (strip + Title Case) | Implemented | `test_edit_transaction` |
| FR-7 | Delete transaction (POST only) | Implemented | `test_delete_transaction` |
| FR-8 | Users cannot read/modify others' transactions | Implemented | `test_cannot_edit_another_users_transaction` |
| FR-9 | Dashboard shows monthly income/expense/net | Implemented | `test_transaction_amounts_shown_on_dashboard` |
| FR-10 | Reports filter by type (and date/category) | Implemented | `test_reports_filter_by_type` |
| FR-11 | CSV export of filtered transactions | Implemented | `test_export_csv` (mimetype + header + row assertions) |
| FR-12 | Charts render from real data (pandas → Plotly) | Implemented | `test_reports_page_renders_with_data`; chart HTML emitted only with data |

## 4. Non-functional requirements

| # | Requirement | Approach |
|---|---|---|
| NFR-1 | Conventional Flask structure | App factory + blueprints (`app/__init__.py`, `app/routes.py`, `app/auth.py`) |
| NFR-2 | CSRF protection on every state-changing form | Flask-WTF `hidden_tag()` in all form templates |
| NFR-3 | Passwords never stored in plaintext | Werkzeug `generate_password_hash` (salted) |
| NFR-4 | Deterministic, socket-free test suite | `TestingConfig` (in-memory SQLite, CSRF disabled), app-factory per test |
| NFR-5 | CI-verified on every push | flake8 + pytest (3.10/3.12) + factory smoke — [spec-ci.md](spec-ci.md) |

## 5. Architecture at a glance

```mermaid
flowchart LR
    B["Browser (Jinja2 templates, Bootstrap 5)"] -->|forms + CSRF| R["Flask blueprints (routes, auth)"]
    R --> M["SQLAlchemy models (User, Transaction)"]
    R --> A["pandas + Plotly analytics"]
    M --> DB[("SQLite instance/app.db")]
```

Details: [spec-backend.md](spec-backend.md) (routes & data), [spec-engine.md](spec-engine.md)
(analytics pipeline), [spec-data.md](spec-data.md) (model & persistence).

## 6. Milestones

| Milestone | Status |
|---|---|
| M1 — App factory, blueprints, config classes | Done (initial) |
| M2 — Auth (register/login/logout, hashing, CSRF) | Done (initial) |
| M3 — Transaction CRUD with ownership checks | Done (initial) |
| M4 — Dashboard + reports + Plotly charts + CSV export | Done (initial) |
| M5 — Startup bug fixes (imports, Werkzeug/Flask 3 compat, template context) | Done (stabilization) |
| M6 — Test suite (18 cases) + CI workflow + LICENSE | Done (hardening) |
| M7 — `?next=` open-redirect protection | Done (hardening) |
| M8 — Money-precision migration (Float → Numeric) | Planned — [roadmap.md](roadmap.md) |
| M9 — Login rate limiting + session hardening | Planned — [roadmap.md](roadmap.md) |

## 7. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Money stored as `Float` → rounding artifacts | Documented in [spec-data.md](spec-data.md) §2 with migration plan on the roadmap; display formats to 2 decimals |
| CSRF disabled in tests leaking into prod config | `TestingConfig` is separate; production `Config` keeps Flask-WTF enabled |
| Session cookie flags unset (plain-HTTP local app) | Documented posture in [security.md](security.md) §3 with the exact hardening steps if ever hosted |
| Template/context regressions (e.g. footer year) | Central `current_year` context processor; suite renders every page |
