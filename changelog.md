# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] — 2026-12-18

### Added
- **Test suite** — 18 pytest cases covering auth (registration uniqueness,
  password confirmation, login/logout, wrong-credential rejection, redirect
  behavior) and transactions (CRUD, cross-user access denial, dashboard
  aggregation, report filtering, CSV export) over an in-memory SQLite app
  factory.
- **CI workflow** — flake8 lint, pytest on Python 3.10 & 3.12 (fail-fast
  disabled), and an app-factory smoke check; verified green in run
  [50310868058](https://github.com/Arvind826688/PersonalFinanceTracker/actions/runs/50310868058).
- **LICENSE** — MIT file at the root (matches the long-declared
  `"license": "MIT"` in package metadata).
- **Open-redirect protection** — `?next=` targets must be relative
  (`_safe_next_page` in `app/auth.py`); absolute URLs and other schemes are
  discarded.
- **Template context** — `current_year` injected app-wide; footer no longer
  calls an undefined `now()`.
- Documentation system (22 files: plan, roadmap, changelog, specs,
  security/privacy/terms, research log, glossary, ADRs, commit history,
  play listing).

### Fixed
- **Startup-breaking import** — routes/auth imported `app.forms` but the
  module was `form.py`; renamed to `forms.py` (old file removed).
- **Werkzeug 3.x compatibility** — `from werkzeug.urls import url_parse` was
  removed upstream; replaced with stdlib `urlparse`/`urljoin` logic.
- **Flask 3 compatibility** — `run.py` referenced the removed
  `app.config['ENV']` key; startup now uses the modern API.
- **Broken template global** — `base.html` called undefined `now()`, causing
  a 500 on every page; replaced with the `current_year` context processor.
- **CSS path mismatch** — templates referenced `css/style.css` while the file
  is `css/styles.css`; custom styles now load.
- **Date default bug** — `Transaction.date` default was evaluated once at
  import time (every new row got the process-start date); now per-row
  `date.today`.

### Changed
- README corrected (test count 17 → 18) and extended with capability notes
  (open-redirect protection, CSRF, ownership checks) and the documentation
  index.

## [1.0.0] — 2026-12-18 (initial implementation)

### Added
- Flask application factory (`create_app`) with instance-relative config and
  `instance/app.db` auto-creation.
- Blueprints: `auth` (register/login/logout) and `main` (dashboard,
  transaction CRUD, reports, CSV export).
- Models: `User` (hashed passwords via Werkzeug) and `Transaction`
  (type/category/amount/date/notes/timestamp) with per-user cascade.
- WTForms: LoginForm, RegistrationForm (uniqueness validators),
  TransactionForm (type/category/amount/date/notes), FilterForm.
- Bootstrap 5 UI with dark theme; Plotly dashboard pie and report charts
  (monthly income-vs-expense bars, category pie) rendered via pandas.
- CSRF protection via Flask-WTF on all forms; login-required on all ledger
  pages; per-user ownership checks on edit/delete.

[1.0.1]: https://github.com/Arvind826688/PersonalFinanceTracker/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Arvind826688/PersonalFinanceTracker/releases/tag/v1.0.0
