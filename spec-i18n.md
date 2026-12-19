# Spec — i18n (spec-i18n)

Internationalization & localization posture for the Personal Finance Tracker.

## 1. Current state (and why)

- **UI language:** English only. The app is a single-user personal tool with
  English templates, flashes, and error strings.
- **No i18n framework** is wired (no Babel/gettext, no `translations/`
  directory, no locale negotiation) — deliberate: wiring i18n would touch
  every template and every test-asserted message string for zero current
  user value. Recorded as an explicit posture decision
  ([decisions.md](decisions.md) ADR-PFT-3), not an omission.

## 2. What is already locale-safe (kept that way)

| Aspect | State |
|---|---|
| Storage encoding | UTF-8 end-to-end (SQLite text, Jinja2 auto-escape, CSV written by the `csv` module with UTF-8) |
| Dates in tables | ISO `YYYY-MM-DD` — locale-neutral and sort-stable |
| Date parsing | fixed `%Y-%m-%d` format in forms/filters — no locale-dependent parsing anywhere |
| Amount presentation | `"%".2f"|format` — dot decimal separator by design; no locale module used |
| Sorting | SQL `ORDER BY` on dates; codepoint ordering elsewhere |
| Timestamps | stored UTC (`datetime.now(timezone.utc)`); never rendered with locale formatting |
| Category data | user free text; Title Case normalization is script-agnostic (Python `str.title`) |

## 3. Boundaries of the current design (documented, accepted)

- **Single currency** — `$` is presentation-only; no FX, no per-user currency
  ([plan.md](plan.md) §2).
- **Server-local calendar month** — "this month" uses the server's clock
  (`date.today()`); a traveler in another timezone sees server-relative
  months. Acceptable for a local app; per-user timezone would require user
  settings (scope revision).
- **English-only error strings** — asserted by tests
  ([spec-errors.md](spec-errors.md) §6); see ADR-PFT-3 for the extraction
  plan if this ever changes.

## 4. Rules for contributors (keep the door open)

1. Never concatenate user-facing strings; keep whole literals with `{}`-style
   placeholders so future extraction is mechanical.
2. Never call `locale.*` or format numbers/dates with locale-dependent APIs.
3. Keep date parsing/formatting on the fixed ISO pattern.
4. New templates: keep text in markup (not computed in Python) — templates
   are the extraction unit for gettext.
5. Any new user-facing message needs its asserting test updated in the same
   commit ([commits.md](commits.md)).

## 5. Revisit triggers

Open an ADR before localizing if any of these change:
- a second UI language is actually wanted by the owner;
- multi-currency support is added (would pair with per-user locale for money
  formatting);
- the app is deployed for external users (would also trigger the security
  hardening list in [security.md](security.md) §3).

Estimated future shape: Flask-Babel, `translations/` with message IDs =
current English strings, `format_decimal` for amounts, timezone as a user
setting. A MINOR release per [spec-delivery.md](spec-delivery.md) §6.
