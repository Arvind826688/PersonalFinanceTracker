# Glossary

Terms as used in this project's documentation.

## Framework & architecture

**App factory** — `create_app(config_class)` builds a configured Flask
instance; enables one-app-per-test ([spec-backend.md](spec-backend.md) §1).

**Blueprint** — Flask route group; PFT has `auth` and `main`.

**Application context** — Flask runtime scope in which `db`/`current_user`
operate; tests wrap every fixture in one.

**Instance folder** — Flask's per-deployment directory (`instance/`); holds
`app.db`, intentionally not version-controlled.

**PRG (Post/Redirect/Get)** — success path for every mutating form: commit →
flash → redirect; refresh-safe.

**TestingConfig** — subclass with in-memory SQLite + CSRF disabled; the only
place CSRF may be turned off.

## Data

**Transaction** — one ledger row: type (income|expense), category, amount,
date, notes, UTC timestamp; owned by exactly one user.

**Owner** — the `User` a transaction belongs to; every route filters by or
verifies it (IDOR control).

**Category** — free-text label normalized to Title Case on write; filtered
case-insensitively.

**Ledger** — the user's full transaction set.

**Business date vs. timestamp** — `date` is what the user says a transaction
happened; `timestamp` is when the row was created (UTC, indexed).

**Float (amount)** — current storage type; exact-decimal migration planned
([roadmap.md](roadmap.md) §1).

**Salted hash** — Werkzeug's password storage (never plaintext) via
`set_password`/`check_password`.

## Auth & security

**SECRET_KEY** — Flask's signing key for the session cookie; dev fallback
exists, real key required for persistent use.

**CSRF token** — Flask-WTF per-form hidden token rejecting cross-site POSTs;
disabled only in TestingConfig.

**Remember-me** — `login_user(remember=True)`; lifetime =
`PERMANENT_SESSION_LIFETIME` (31 days default).

**Session protection** — Flask-Login mode (`basic` default, `strong`
proposed) that invalidates sessions on identity/UA change.

**Open redirect** — redirecting to an attacker-supplied absolute URL; blocked
by `_safe_next_page` accepting relative targets only.

**IDOR** — Insecure Direct Object Reference (accessing `/edit_transaction/<id>`
of another user); prevented by ownership checks with a combined
not-found/no-permission response.

**User enumeration** — revealing whether a username exists via differing
login errors; avoided by an identical invalid-credentials message.

**SameSite / HttpOnly / Secure** — cookie attributes; defaults and hardening
values in [security.md](security.md) §3.

**SECRET_KEY_FALLBACKS** — Flask 3.1 mechanism for rotating the signing key
without invalidating sessions.

## UX & presentation

**Flash message** — one-shot Bootstrap alert (`success|danger|info|warning`)
rendered under the navbar.

**Datalist** — HTML input suggestion list backing the category field
(suggestions, not restrictions).

**PRG flash pattern** — see PRG; the flash is how the redirect reports the
outcome.

**CDN load** — Bootstrap/Plotly fetched from public CDNs with integrity
hashes (Bootstrap) on page render.

**Dark theme** — the only theme; tokens in [spec-visual.md](spec-visual.md) §1.

## Process

**ADR** — architecture decision record ([decisions.md](decisions.md)).

**Keep a Changelog / SemVer** — changelog format and versioning policy
([changelog.md](changelog.md), [spec-delivery.md](spec-delivery.md) §6).

**CSV export** — `/export/csv` filtered download; header is a de-facto
interface.

**App-factory smoke check** — CI step proving `create_app` + a real route
work end-to-end.
