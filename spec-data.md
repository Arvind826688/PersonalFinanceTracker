# Spec — Data (spec-data)

Data model, persistence, and integrity for the Personal Finance Tracker.

## 1. Entity model

```mermaid
erDiagram
    USER ||--o{ TRANSACTION : owns
    USER {
        int id PK
        string username UK "unique, indexed, 3-64 chars"
        string email UK "unique, indexed"
        string password_hash "Werkzeug salted hash"
    }
    TRANSACTION {
        int id PK
        int user_id FK
        string type "income | expense"
        string category "<=50, Title Case on write"
        float amount "documented: Float (roadmap: Numeric)"
        date date "per-row default today"
        string notes "optional, <=200"
        datetime timestamp "UTC, indexed"
    }
```

### User (`app/models.py`)
- `UserMixin` provides Flask-Login's `is_authenticated`, `get_id`, etc.
- `set_password()` / `check_password()` wrap Werkzeug hashing (salted,
  scrypt/pbkdf2 by Werkzeug default); column is 256 chars for hash headroom.
- `transactions` relationship: `lazy='dynamic'` (query-able), cascade
  `all, delete-orphan` — deleting a user removes their ledger.

### Transaction
- Ownership via `user_id` FK; every route filters by the current user
  (`filter_by(owner=current_user)` / `user_id == current_user.id`) and
  edit/delete additionally verify `transaction.owner != current_user` before
  acting — the access-control invariant tested by
  `test_cannot_edit_another_users_transaction`.
- `type` is a constrained string (`income` | `expense`) enforced by the
  SelectField, not a DB constraint.
- `category` is user free-text normalized on write (`.strip().title()`) —
  "food", "FOOD", " food " all persist as "Food"; report filtering is
  case-insensitive (`ilike`) over stored values.
- `date` (business date) vs `timestamp` (row creation, UTC, indexed) —
  sorting is `date DESC, timestamp DESC`.
- **`amount` is `db.Float`** — a known precision compromise, documented here
  and on the roadmap ([roadmap.md](roadmap.md) §1): ledger sums belong in
  `Numeric(12,2)`/Decimal; presentation already formats to 2 decimals.

## 2. Persistence

| Aspect | Value |
|---|---|
| Engine | SQLite (single file) |
| Location | `instance/app.db` (Flask instance folder, auto-created) |
| URI override | `SQLALCHEMY_DATABASE_URI` env var |
| Schema creation | `db.create_all()` in the app factory on startup |
| Migrations | none shipped (create_all only) — see below |
| Test database | `sqlite:///:memory:` via `TestingConfig`, `create_all`/`drop_all` per test |

**Migration posture:** schema changes currently require deleting/recreating
the dev database. The roadmap's Numeric migration will introduce the first
real migration (either Flask-Migrate/Alembic or a documented one-shot script)
— tracked in [decisions.md](decisions.md) ADR-PFT-4 (proposed).

## 3. Data lifecycle

- **Create:** validated form → model → commit → flash + redirect (PRG
  pattern; refresh never re-submits).
- **Update:** same form pre-populated via `TransactionForm(obj=transaction)`;
  on POST the same normalization (Title Case category) applies.
- **Delete:** POST-only route; cascade nothing (transaction is a leaf).
- **User deletion:** cascade removes their transactions (SQLAlchemy cascade,
  not a shipped route — user deletion is out of scope today).

## 4. Export format (`/export/csv`)

```
ID,Date,Type,Category,Amount,Notes
7,2026-12-01,expense,Food,12.5,lunch
```

- Ordered by `date DESC`; mirrors the current report filter (start/end date,
  type, category).
- `Content-Disposition: attachment; filename=transactions.csv`;
  mimetype `text/csv` — asserted by `test_export_csv`.
- `Notes` may contain commas — the writer is Python's `csv` module
  (RFC-4180 quoting), so the export round-trips into any spreadsheet.
- The roadmap's import feature re-uses exactly this header
  ([roadmap.md](roadmap.md) §5).

## 5. Data integrity & validation summary

| Rule | Enforced by | Layer |
|---|---|---|
| Username unique, 3–64 | `RegistrationForm.validate_username` + DB unique index | form + DB |
| Email format + unique | `Email()` validator + DB unique index | form + DB |
| Password ≥6, confirmed | `Length(min=6)` + `EqualTo('password')` | form |
| Amount required, numeric | `FloatField` (roadmap: `DecimalField(places=2)`) | form |
| Date valid, defaults today | `DateField(format='%Y-%m-%d', default=date.today)` | form |
| Notes ≤200 | `Length(max=200)` | form |
| Type ∈ {income, expense} | `SelectField` choices | form |
| CSRF on all writes | Flask-WTF `hidden_tag()` | view |
| Ownership on every access | `owner == current_user` checks | route |
| Category normalization | `.strip().title()` on write | route |

## 6. Privacy-relevant storage notes

- Only **username, email, password hash, and the transactions you enter** are
  stored — nothing else ([privacy-policy.md](privacy-policy.md) §3).
- No IPs, no user agents, no tracking fields anywhere in the schema.
- Backing up = copying `instance/app.db` (documented operator note in
  [spec-delivery.md](spec-delivery.md)).
