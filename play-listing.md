# Play Listing — Hands-on Scenarios

Guided, self-verifying scenarios for the Personal Finance Tracker. Each play:
goal, steps, expected outcome, and the test that automates the same behavior
(expectations you can trust).

## Play 1 — First ledger entry (2 minutes)

- **Goal:** record your first expense and see it reflected.
- **Steps:** `python run.py` → register → log in → Add Transaction →
  Expense / Food / 12.50 / today → Save.
- **Expected:** green flash "Transaction added successfully!"; dashboard
  shows **Expenses $12.50**, net −$12.50, and the row (red-tinted) in history.
- **Automated by:** `tests/test_transactions.py::test_add_transaction`.

## Play 2 — The month at a glance

- **Goal:** see aggregation work.
- **Steps:** add Salary 2000 (income) + three expenses (Food 12.50, Transport
  3.20, Rent 800) in the current month → view dashboard.
- **Expected:** Income $2000.00 · Expenses $815.70 · Net $1184.30; pie shows
  Rent dominant; history lists newest first.
- **Automated by:** `test_transaction_amounts_shown_on_dashboard` (sums
  render), `test_reports_page_renders_with_data`.

## Play 3 — Category hygiene (normalization)

- **Goal:** prove sloppy input can't fragment your categories.
- **Steps:** add expenses with category `  food `, `FOOD`, `Food` → check the
  history column and the dashboard pie.
- **Expected:** all three rows display "Food"; the pie shows **one** Food
  slice summing all three amounts.
- **Mechanics:** `.strip().title()` on every write ([spec-data.md](spec-data.md) §1).

## Play 4 — Edit with the same rules

- **Goal:** edits follow write-path invariants.
- **Steps:** edit the Transport row → change category to `transport`, amount
  3.25 → save → check row + pie.
- **Expected:** row reads "Transport" (Title Case applied again), amount
  $3.25; totals update.
- **Automated by:** `test_edit_transaction`.

## Play 5 — Reports: filter → see → export

- **Goal:** the filter-see-export triangle.
- **Steps:** Reports → set type = Expense (leave dates empty) → Filter →
  Export Results to CSV.
- **Expected:** table shows only expenses (no Salary row); pie counts
  expenses only; the downloaded CSV's rows match the table exactly
  (header `ID,Date,Type,Category,Amount,Notes`).
- **Automated by:** `test_reports_filter_by_type`, `test_export_csv`.
- **Cross-check:** [spec-data.md](spec-data.md) §4 documents the format.

## Play 6 — Strangers can't touch your ledger

- **Goal:** verify the ownership wall.
- **Steps:** register a second user (mallory) → log out of alice → log in as
  mallory → paste alice's edit URL `/edit_transaction/<alice_id>` → submit a
  change.
- **Expected:** red flash "Transaction not found or you do not have
  permission to edit it." → dashboard; alice's row unchanged when she logs
  back in.
- **Automated by:** `test_cannot_edit_another_users_transaction`.
- **Why the combined message:** [spec-errors.md](spec-errors.md) §4 (no
  existence oracle).

## Play 7 — Auth wall & safe redirect

- **Goal:** anonymous users are walled; intended destination survives login.
- **Steps:** log out → open `/` directly → redirected to login → log in.
- **Expected:** land on the dashboard (the page you wanted); try a crafted
  `?next=https://evil.example` → still lands on the dashboard (absolute
  targets discarded).
- **Automated by:** `test_dashboard_requires_login`,
  `test_authenticated_user_is_redirected_from_login`; redirect rule in
  [security.md](security.md) §4.

## Play 8 — Registration guards

- **Goal:** duplicate and mismatched registrations rejected.
- **Steps:** register `alice` again with a new email → blocked with
  "Please use a different username." Register with mismatched passwords →
  blocked with "Passwords must match."
- **Expected:** no second alice exists.
- **Automated by:** `test_register_rejects_duplicate_username`,
  `test_register_rejects_mismatched_passwords`.

## Play 9 — Failure-tolerant charts

- **Goal:** filters that match nothing behave well.
- **Steps:** Reports → category = `zzzz` (matches nothing) → Filter.
- **Expected:** info alert "No data available for the selected filters…" —
  no empty chart frames, no errors; the table reports no matches.
- **Mechanics:** chart construction guards (`dropna`, emptiness checks),
  [spec-engine.md](spec-engine.md) §3.

## Play 10 — Contributor onboarding path

- **Goal:** clone → green → first change.
- **Steps:**
  1. Plays 1–5. 2. `pytest -v` (18 pass) + `flake8 app/ tests/ config.py run.py
     --max-line-length=100` (clean).
  3. Read [plan.md](plan.md) §2 scope + [decisions.md](decisions.md).
  4. Take a [roadmap.md](roadmap.md) item or fix a spec gap; tests in the same
     change ([commits.md](commits.md)).
- **Exit:** CI green on your branch ([spec-ci.md](spec-ci.md)).
