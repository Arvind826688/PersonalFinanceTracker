# Spec — Engine (spec-engine)

The analytics engine: how data flows from SQLAlchemy rows to the numbers and
charts the user sees, plus the form-processing pipeline.

## 1. Pipeline overview

```mermaid
flowchart LR
    Q["SQLAlchemy query (filtered, aggregated)"] --> DF["pandas.DataFrame"]
    DF --> V["clean: to_numeric, dropna"]
    V --> PX["plotly.express figure"]
    PX --> HTML["pio.to_html(full_html=False)"]
    HTML --> T["template renders fragment | safe"]
```

Both chart surfaces (dashboard pie, report bar/pie) use this identical
pipeline; only query shape and figure type differ.

## 2. Dashboard computation (`routes.index`)

1. **History:** paginated (10/page) query ordered `date DESC, timestamp DESC`
   for `owner == current_user`.
2. **Monthly sums:** two scalar aggregates —
   `sum(amount) where type='income' and date >= start_of_month` and the same
   for expenses — `or 0.0` when NULL (empty month).
3. **Net:** `income - expenses` computed in Python (formatting to 2 decimals
   happens in templates via `"%.2f"|format`).
4. **Category pie:** `GROUP BY category` over current-month expenses →
   DataFrame → `px.pie(names='Category', values='Amount')`.
5. **Empty handling:** charts are `None` when there's no data; templates show
   no chart block at all (never an empty chart frame).

Month boundary: `date.today().replace(day=1)` — server-local calendar month
(no user-configurable timezone in scope; see [spec-i18n.md](spec-i18n.md)).

## 3. Reports computation (`routes.reports`)

1. **Filters** (GET args or form, applied only when present):
   - `start_date` / `end_date` → inclusive range on `Transaction.date`
   - `transaction_type` → exact match
   - `category` → case-insensitive `ilike('%term%')` substring
2. Rows → DataFrame with columns `Date, Type, Category, Amount`.
3. **Monthly bar chart:** `Month = to_period('M')` →
   `groupby(['Month','Type']).sum().unstack()` → grouped bar figure with
   `y_cols` chosen from whichever of income/expense exist in the data
   (handles income-only or expense-only months without KeyError).
4. **Category pie:** expense rows only → `groupby('Category')['Amount'].sum()`
   → pie figure.
5. The same filtered query feeds the transactions table and the CSV export
   link, so **what you filter is what you see is what you export**.

### Numerical caveat (documented)
Aggregation happens over `Float` amounts today; float addition can produce
`0.30000000000000004`-class artifacts in sums. Templates mask it (2-decimal
format), and the exact-decimal migration is roadmap item #1
([roadmap.md](roadmap.md), analysis in [research-log.md](research-log.md) R2).

## 4. Form-processing pipeline

Standard Flask-WTF cycle on every POST route:

```
request → CSRF verify (hidden_tag token) → form.validate_on_submit()
        → (valid) build/update model → db.session.commit()
        → flash(status) → redirect (PRG)
        → (invalid) re-render form; WTForms renders field errors
```

- **PRG (Post/Redirect/Get)** on success — refresh-safe, no double submits.
- **Normalization point:** category `.strip().title()` happens in the route
  before persistence, so edit and add share identical semantics.
- **Error rendering:** field-level errors use Bootstrap `is-invalid` +
  `invalid-feedback` classes via the shared `_form_helpers.html` macro.

## 5. Complexity & performance envelope

| Path | Cost | Notes |
|---|---|---|
| Dashboard | O(rows this month) for sums via SQL; pagination caps history render at 10 | indexes on `timestamp` help ordering |
| Reports | O(filtered rows) — `.all()` materializes the whole filtered set for pandas | fine for a personal ledger (10³–10⁴ rows); a `LIMIT`+aggregate-only mode is the documented scaling path if ever needed |
| Charts | O(categories) or O(months) points | Plotly JSON payload embedded per page |

No caching: totals are recomputed per request — deliberate simplicity
([decisions.md](decisions.md) ADR-PFT-2); a local ledger doesn't need it and
correctness stays trivial.

## 6. Extension points (kept within scope)

- New chart types attach at step 3/4 of §3 — the DataFrame boundary is the
  seam (e.g., roadmap's date-range presets only change the filter inputs).
- The CSV export already shares the report's filter block; the roadmap's
  import feature validates against the same field set, giving a symmetric
  in/out pipeline ([roadmap.md](roadmap.md) §5).
