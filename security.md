# Security (security.md)

Threat model, implemented controls, and hardening paths for the Personal
Finance Tracker. Posture: **a local, single-user web app holding sensitive
personal financial data** — the security bar is therefore higher than a
demo, and every gap is stated plainly.

## 1. Security stance (plain statement)

PFT is designed to run on your machine for you. Its data (your transactions)
is sensitive; its threat model assumes the app is reachable only by you —
localhost or a trusted, access-controlled network. The implemented controls
below are real and tested; the accepted gaps in §6 are the ones that matter
*if you expose it beyond your machine*.

## 2. What is implemented (and verified)

| Control | Implementation | Verification |
|---|---|---|
| Password hashing | Werkzeug `generate_password_hash` (salted) via `User.set_password`; plaintext never stored | `test_register_creates_user` asserts `check_password` |
| Login flow | Flask-Login session; unknown-user and wrong-password produce **identical** responses (no enumeration) | `test_login_wrong_password`, `test_login_unknown_user` |
| Session integrity | Flask signed-cookie session (SECRET_KEY); HttpOnly is Flask's default (`SESSION_COOKIE_HTTPONLY=True`) | framework default, documented |
| CSRF | Flask-WTF token on every form (`hidden_tag()`); POST-only mutations | forms verified in templates; mutation routes POST-only |
| Access control (IDOR) | every ledger query filtered by current user; edit/delete re-check ownership with a combined not-found/no-permission response | `test_cannot_edit_another_users_transaction` |
| Auth wall | `@login_required` on dashboard/CRUD/reports/export | `test_dashboard_requires_login` |
| Open-redirect defense | `?next=` restricted to relative targets (stdlib `urlparse` check) | code path in `app/auth.py`; [spec-backend.md](spec-backend.md) §4 |
| Input validation | WTForms on all inputs (lengths, types, choices, email, password rules) | registration/transaction tests |
| SQL injection | SQLAlchemy ORM expressions only — no string-built SQL anywhere | code review surface: `app/routes.py` |
| XSS | Jinja2 auto-escaping everywhere; no `| safe` on user data (only on Plotly's own generated fragment); category/notes/username all escaped | template audit + [spec-visual.md](spec-visual.md) §3 |
| Static assets | Bootstrap 5.3.2 from jsDelivr **with integrity + crossorigin** hashes; Plotly from official CDN | base.html |

## 3. Configuration hardening (deployment)

Per the [Flask configuration docs](https://flask.palletsprojects.com/en/stable/config/)
and [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html):

| Setting | Dev (current) | If ever hosted |
|---|---|---|
| `SECRET_KEY` | fallback dev default | **required**: `secrets.token_hex()`; rotate with `SECRET_KEY_FALLBACKS` (Flask ≥3.1) |
| `SESSION_COOKIE_SECURE` | False (HTTP) | True (TLS at proxy) |
| `SESSION_COOKIE_SAMESITE` | None → effectively browser default | `"Lax"` explicit (roadmap §3) |
| `PERMANENT_SESSION_LIFETIME` | 31 days (remember-me) | shorten (roadmap §3) |
| Flask-Login `session_protection` | basic (default) | `"strong"` (roadmap §3) |
| Debug mode | `debug=True` in run.py | must be off (`gunicorn`/`flask run` without `--debug`) |
| `TRUSTED_HOSTS` | unset | set to your hostname (Flask ≥3.1) |

## 4. Threat model (STRIDE-lite)

| Threat | Vector | Status |
|---|---|---|
| Spoofing | credential guessing on `/auth/login` | **Partially mitigated** — hashed passwords, no lockout yet (rate limiting is roadmap #2) |
| Tampering | forged requests to mutation routes | **Mitigated** — CSRF tokens + POST-only + ownership checks |
| Repudiation | no audit log | **Accepted** — single-user personal tool; no logging subsystem in scope |
| Information disclosure | template XSS; CSV of others' data; verbose identity errors | **Mitigated** — auto-escape, user-scoped queries, combined error messages |
| Denial of service | login brute force; huge POSTs | **Partially mitigated** — no rate limit / no MAX_CONTENT_LENGTH yet (roadmap) |
| Elevation of privilege | no roles exist | n/a |

## 5. Analytics-layer safety

- Chart fragments are the only `| safe` usage; the fragment is produced by
  Plotly's serializer from server-built DataFrames, not from user HTML.
  User-controlled strings (categories) enter as JSON data inside Plotly's
  payload — Plotly's HTML export escapes its own JSON embedding.
- pandas conversions (`to_numeric(errors='coerce')`, `dropna`) prevent chart
  crashes from odd persisted values (robustness, not security).

## 6. Accepted gaps (explicit, roadmap-linked)

| Gap | Why accepted today | Path |
|---|---|---|
| No login rate limiting | local single-user; CI suite has no throttling assumptions | [roadmap.md](roadmap.md) §2 |
| No HTTPS story shipped | app is localhost-first | §3 table + [spec-delivery.md](spec-delivery.md) §4 |
| Remember-me lifetime 31 days | framework default | roadmap §3 |
| No password change/reset UI | no email infrastructure in scope | roadmap §4 (change password first) |
| Float money (precision, not attack surface) | legacy of initial schema | roadmap §1 |
| No audit/audit-log | out of scope | accepted |

## 7. Dependency security

Runtime deps are the Flask stack + pandas/Plotly; all pulled with `>=`
floors. No lockfile is shipped (pip-resolved at install). When the app is
hosted beyond localhost, add `pip-audit`/Dependabot before anything else —
listed in [spec-ci.md](spec-ci.md) §6 and the roadmap.

## 8. Reporting

Personal project — no bounty/SLA. Open an issue at
https://github.com/Arvind826688/PersonalFinanceTracker/issues with details;
for anything you'd rather not post publicly, say so in the issue and the
maintainer will follow up.
