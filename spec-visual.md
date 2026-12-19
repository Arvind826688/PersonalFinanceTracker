# Spec — Visual (spec-visual)

Presentation standards: UI theming, template conventions, charts, docs
diagrams, and the visual vocabulary used everywhere.

## 1. UI theming (Bootstrap 5 + custom layer)

| Token | Value | Usage |
|---|---|---|
| Background | `#0f172a` (--bg) | page |
| Surface | `#1e293b` (--surface) | cards, navbar, toolbar |
| Surface alt | `#0b1220` (--surface-alt) | inputs, headers/footers of cards |
| Border | `#334155` (--border) | all card/input borders |
| Text | `#f1f5f9` (--text); `#94a3b8` (--muted) | primary / secondary |
| Accent | `#6366f1` (--accent), hover `#4f46e5` | primary buttons, active states, focus rings |
| Status | `#22c55e` green, `#f59e0b` amber, `#ef4444` red | connected/semantic states |

- Framework: **Bootstrap 5.3.2 from jsDelivr with integrity hashes** (pinning
  documented in [security.md](security.md) §6).
- Dark theme only — a deliberate single-theme tool; `[data-bs-theme="dark"]`
  hooks exist in CSS for a future toggle (not planned; scope,
  [decisions.md](decisions.md) ADR-PFT-1).

## 2. Template conventions

- `base.html` owns: head (meta, CDN links, custom CSS), navbar (auth-aware),
  flash region, content block, footer (`current_year`), Bootstrap bundle.
- Forms share `_form_helpers.html` macros → consistent field markup
  (`form-label`, `form-control`, `is-invalid` + `invalid-feedback`).
- Tables share the classes `table table-striped table-hover` with row tint
  by type (`table-success` income / `table-danger` expense).
- All template URLs come from `url_for` — no hardcoded paths.

## 3. Charts (Plotly)

- `pio.to_html(fig, full_html=False, include_plotlyjs='cdn')` → inline div +
  JSON payload; CDN script loads once per page via Plotly's own loader.
- Margins tightened on the dashboard pie (`t=40, b=0, l=0, r=0`); bar charts
  get an explicit y-axis title ("Amount").
- Titles are data-descriptive ("Expenses by Category (This Month)", "Income
  vs Expenses Over Time", "Spending by Category") — no decorative charts.
- Charts render **only with data**; absence is communicated in text
  ([spec-ux.md](spec-ux.md) §3).

## 4. Docs visuals

- Mermaid diagrams: `flowchart LR` for architecture, `erDiagram` for data
  ([spec-data.md](spec-data.md) §1), sequence-free by design (request flows
  are simple enough for route tables).
- File trees in `text` fenced blocks with box-drawing characters, matching
  the real repo tree.
- Tables over prose for any enumerable facts (routes, forms, config).

## 5. Text & language standards

- UI strings: sentence case, plain verbs ("Add Transaction", "Export Results
  to CSV"), no exclamation marks except success flashes ("Transaction added
  successfully!").
- Flash categories map to Bootstrap alert classes 1:1
  ([spec-ux.md](spec-ux.md) §3) — category names are the interface.
- Documentation: same cross-link discipline as the rest of the system
  (README index table → every doc reachable in one hop).

## 6. Static assets

| Asset | Path | Role |
|---|---|---|
| styles.css | `app/static/css/styles.css` | theme tokens, table alignment, card titles, fixed footer treatment |
| (favicon) | not shipped | default; adding one is trivial and unscheduled |

The stylesheet is small and dependency-free (no build step, no CSS framework
build) — edit-and-refresh, consistent with the no-toolchain delivery
([spec-delivery.md](spec-delivery.md) §1).

## 7. Print & export appearance

CSV export is raw data (no styling by design). Browser print of the dashboard
keeps Bootstrap's print defaults; no print stylesheet is shipped — noting the
boundary so it isn't mistaken for an omission in the reports feature.
