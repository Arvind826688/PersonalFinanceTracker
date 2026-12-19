# Roadmap

Future work for **PersonalFinanceTracker**, strictly inside the declared
scope: a private, single-user personal ledger with auth, transaction CRUD,
dashboard, reports, and CSV export. Items below close gaps within that scope
or harden what exists — no new product categories (budgeting, bank sync, and
sharing remain out of scope, [plan.md](plan.md) §2).

Legend: 🔎 researched (see [research-log.md](research-log.md)) · 🧪 test strategy known · 📄 spec exists

## Next (v1.1.0) — correctness & hardening

### 1. Money precision: `Float` → `Numeric(12, 2)` 🔎🧪
`Transaction.amount` is a `db.Float` (the source even carries the caveat
comment). IEEE-754 floats accumulate rounding error on sums; ledger math
demands exact decimals. Plan: new column type `db.Numeric(12, 2)`, a one-shot
SQLite migration (batch update casting existing values), form field
`DecimalField` with `places=2`, and sum queries returning `Decimal`.
- Tested with summation round-trips (0.1 + 0.2 class cases).
- Reference analysis: [research-log.md](research-log.md) R2.
- Wire-visible change: none in templates (`%.2f` formatting already); only
  computation and storage become exact.

### 2. Login rate limiting 🧪📄
No throttle exists on `/auth/login` today. Add a simple per-username+IP
attempt counter (in-memory or SQLite table) with exponential backoff and a
lockout window — OWASP Authentication Cheat Sheet patterns, sized for a
single-process local app (no Redis dependency).
- Tests: N wrong passwords → 429/locked message; window expiry restores.

### 3. Session hardening 🔎🧪📄
Per [Flask config docs](https://flask.palletsprojects.com/en/stable/config/)
and [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html):
- `SESSION_COOKIE_SAMESITE = "Lax"` (explicit; CSRF already token-protected).
- `PERMANENT_SESSION_LIFETIME` shortened from 31 days for remember-me tokens.
- `login_manager.session_protection = "strong"` (Flask-Login) — invalidates
  sessions on identity/UA changes.
- `SESSION_COOKIE_SECURE`/`__Secure-` prefix documented as a deployment flag
  (meaningful only over HTTPS — [security.md](security.md) §3).
- Documented SECRET_KEY rotation via `SECRET_KEY_FALLBACKS` (Flask ≥ 3.1).

### 4. Account settings: change password 🧪
Self-service password change (current-password check + confirmation), reusing
the hashing helpers. Closes an obvious personal-ledger need without touching
scope. Tests: wrong current password rejected; new password authenticates.

## Later (v1.2.0) — convenience within scope

### 5. CSV import 🧪📄
Mirror of the export: upload a CSV in the exact exported format, validate
rows with WTForms-style errors, insert. Round-trip test: export → import →
identical set.

### 6. Category management 🧪
Categories are free-text with a `<datalist>` suggestion list today. Add a
per-user category table with rename/re-assign. Keeps FR semantics (case-
insensitive filter) intact; migration maps existing titles.

### 7. Report date-range UX 📄
Preset ranges (this month, last 30/90 days, YTD) alongside the two date
fields. Pure template/filter-layer change; [spec-ux.md](spec-ux.md) documents
the interaction.

### 8. Data backup bundle 📄
One-click JSON backup (users' own data: transactions + categories) distinct
from CSV. Restores via the CSV-import machinery's validators.

## Explicitly out of scope (do not add without a plan revision)

Budgets/alerts/recurring transactions · bank sync/aggregation (Plaid etc.) ·
multi-user or household sharing · multi-currency · mobile apps · public
multi-tenant hosting · notifications. Rationale in [plan.md](plan.md) §2 and
[decisions.md](decisions.md) ADR-PFT-1.

## Release checklist (every version)

1. CI green (flake8, pytest 3.10/3.12, factory smoke) — [spec-ci.md](spec-ci.md)
2. [changelog.md](changelog.md) updated (Keep a Changelog)
3. Version noted in changelog; README badge/status line refreshed
4. [commits.md](commits.md) convention respected; docs cross-links intact
