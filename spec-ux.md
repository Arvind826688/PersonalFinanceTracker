# Spec — UX (spec-ux)

User experience of the web application: flows, screens, interaction rules,
and feedback patterns.

## 1. Personas & goals

| Persona | Goal |
|---|---|
| Solo user (primary) | track my income/expenses privately; see monthly picture; pull CSV for taxes/spreadsheets |
| Curious developer | read a conventional Flask app; adapt it |

Single-user product: no admin screens, no roles, no sharing UI — by scope
([plan.md](plan.md) §2).

## 2. Screen inventory

| Screen | Route | Contents |
|---|---|---|
| Login | `/auth/login` | username, password, remember-me, link to register |
| Register | `/auth/register` | username, email, password, confirm, submit |
| Dashboard | `/` | 3 stat cards (income/expenses/net), optional category pie, "Add New Transaction" CTA, paginated history with Edit/Delete |
| Transaction form | `/add_transaction`, `/edit_transaction/<id>` | type select, category (datalist suggestions), amount, date, notes, Save/Cancel |
| Reports | `/reports` | filter bar (dates/type/category), charts, filtered table, CSV export button |
| Error pages | any | Flask default (dark theme via CSS); flash messages surface issues inline |

## 3. Key interaction rules

### Navigation & state
- Navbar adapts: anonymous → Login/Register; authed → Dashboard, Add
  Transaction, Reports + "Hello, {name}!" + Logout.
- Brand click → dashboard. Ledger pages redirect anonymous users to login
  (`login_manager.login_view`), and after login the user lands where they
  intended (relative `next` only — [security.md](security.md) §4).

### Forms
- Every form shows inline Bootstrap validation (`is-invalid` +
  `invalid-feedback`) — errors appear under the offending field, never as a
  wall of text.
- Date input defaults to **today** (TransactionForm) so recording an expense
  is two fields + submit.
- Category input is free text with datalist suggestions (Food, Transport,
  Entertainment, Utilities, Rent/Mortgage, Salary, Shopping, Health, Other) —
  suggestions, not restrictions.
- Cancel on the transaction form returns to the dashboard without saving.

### Feedback (flash taxonomy)
| Category | Used for | Color (Bootstrap) |
|---|---|---|
| success | created/updated/deleted, welcome-back | green |
| danger | invalid credentials, not-found/no-permission | red |
| info | logged out | blue |
| warning | malformed filter dates | amber |

Messages are dismissible (Bootstrap `btn-close`), appear below the navbar, and
are phrased in plain English — e.g. *"Transaction not found or you do not
have permission to edit it."* (existence + permission deliberately combined;
[spec-errors.md](spec-errors.md) §4).

### Destructive actions
Delete is **POST-only** behind a JS `confirm()` dialog; no GET-based mutation
exists anywhere (CSRF + link-crawler safety).

### Charts
- Dashboard pie appears only when current-month expense data exists.
- Reports show an explicit "No data available for the selected filters" alert
  when a filter yields nothing (never a blank chart area).
- Plotly widgets load from CDN only on pages that render a chart (base.html
  notes this; keeps the auth pages lightweight).

## 4. Data presentation rules

| Data | Presentation |
|---|---|
| Amounts | `$` + 2 decimals (`$12.50`); income rows tinted green, expense rows red (table-success / table-danger) |
| Dates | ISO `YYYY-MM-DD` in tables (sort-stable, locale-neutral — [spec-i18n.md](spec-i18n.md)) |
| Type | Title-cased ("Expense"/"Income") |
| Notes | shown verbatim, `-` placeholder when empty |
| Word/char count | transaction form footer shows live counts after input events |
| Footer | `© {current_year} Personal Finance Tracker` — context processor, no JS clock |

## 5. Accessibility & responsiveness

- Bootstrap 5 grid: cards stack on narrow screens; tables scroll horizontally.
- All interactive elements are real buttons/links with labels; the category
  datalist keeps native keyboard behavior.
- Color never carries meaning alone (row tint + Type column + amount sign).
- Tab-key indentation works inside the notes textarea (2 spaces, selection
  preserved) — the one custom keyboard handler.

## 6. UX anti-goals (scope)

No onboarding wizard, no drag-and-drop, no theming toggle, no per-user
timezone/currency settings — single-user local tool, dark theme only. Any of
these would be a scope revision ([plan.md](plan.md) §2,
[decisions.md](decisions.md) ADR-PFT-1).
