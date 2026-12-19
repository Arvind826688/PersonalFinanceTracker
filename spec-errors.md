# Spec — Errors (spec-errors)

Error-handling model: validation layers, user feedback, security-consistent
failure behavior, and the test-enforced message contract.

## 1. Layered error model

| Layer | Mechanism | User sees |
|---|---|---|
| Browser/client | HTML5 validation + required fields | native hints |
| Form (WTForms) | validators per field | inline `invalid-feedback` under the field |
| View logic | ownership/permission checks, safe-redirect logic | flash `danger` + redirect |
| Framework | 404/500, CSRF failure | Flask default error page |
| Data layer | constraint violations (unique username/email) | surfaced as form errors by the validators that predict them |

Design rule: **errors are caught at the highest layer that has enough
context** — form validators give field-precise messages; routes never try to
out-validate forms.

## 2. Form validation catalog

| Form error | Trigger | Message (WTForms) |
|---|---|---|
| Username taken | `validate_username` | "Please use a different username." |
| Email taken | `validate_email` | "Please use a different email address." |
| Passwords differ | `EqualTo('password')` | "Passwords must match." |
| Missing required fields | `DataRequired` | "This field is required." |
| Bad email | `Email()` | WTForms default |
| Short password | `Length(min=6)` | length message |
| Oversized category/notes | `Length(max=…)` | length message |
| Invalid date | `DateField(format=...)` | parse message |

CSRF failures (`csrf_token` missing/invalid) reject the POST before any view
code runs — Flask-WTF returns 400.

## 3. View-level failure behavior

| Situation | Behavior | Rationale |
|---|---|---|
| Anonymous access to ledger page | redirect to `/auth/login` (302) | standard `@login_required` flow |
| Login with unknown user **or** wrong password | identical flash "Invalid username or password" | **no user enumeration** — same message, same code path ([security.md](security.md) §4) |
| `?next=` to an absolute/other-site URL | discard; redirect to dashboard | open-redirect defense |
| Edit/delete another user's transaction | flash "Transaction not found or you do not have permission to …" → dashboard | combined message does not reveal whether the id exists — IDOR-safe phrasing (tested by `test_cannot_edit_another_users_transaction`) |
| Malformed filter dates | try/except → flash `warning` (invalid format) → filter skipped | reports still render; export ignores unparseable dates silently (documented) |
| Empty/whitespace-only inputs | form validators reject; category `strip()` prevents whitespace-only categories | data hygiene |

## 4. Existence vs. permission (the IDOR rule)

`edit_transaction`/`delete_transaction` use one combined branch:

```python
if transaction is None or transaction.owner != current_user:
    flash('Transaction not found or you do not have permission to …', 'danger')
    return redirect(url_for('main.index'))
```

- 404-equivalent behavior without a 404 page: outsiders get the same response
  for "doesn't exist" and "exists but not yours".
- Verified by the cross-user test; the phrasing is interface
  ([commits.md](commits.md) §4 discipline).

## 5. System errors & resilience

- **500s:** unhandled exceptions return Flask's default error page; nothing
  logs to external services (none exist). The factory smoke check + tests
  exist to keep unhandled paths near zero.
- **DB errors:** SQLite lock/IO errors surface as 500s (no retry logic —
  single-user, single-process scope).
- **CSRF failure:** 400 from Flask-WTF; the form is re-renderable by
  navigating back (token regenerates).
- **Charts with bad data:** `to_numeric(errors='coerce')` + `dropna()` make
  chart construction robust to odd persisted values; empty → no chart, never
  a crash ([spec-engine.md](spec-engine.md) §3).

## 6. Message change policy

Flash texts and error strings are **asserted in tests** (`b'Invalid username
or password' in response.data` etc.). Changing wording without updating the
asserting test in the same commit fails CI — wording is interface, the same
discipline as the DFS ([spec-ci.md](spec-ci.md) gates).

## 7. Known error-handling gaps (documented, roadmap)

| Gap | Plan |
|---|---|
| No custom 404/500 templates | cosmetic; candidate for the UI-polish bucket on the [roadmap](roadmap.md) |
| No login rate-limit feedback (lockout messages) | ships with rate limiting — [roadmap.md](roadmap.md) §2 |
| Filter date errors only warn on `reports` POST path | unify GET/POST date validation with roadmap date presets |
