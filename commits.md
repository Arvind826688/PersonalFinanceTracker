# Commits — Convention & History

Commit conventions for this repository, plus the verified development history
(grounding [changelog.md](changelog.md)).

## 1. Convention

Conventional Commits style: `type: imperative summary` (lowercase, no
trailing period, ≤72 chars). Types: `feat`, `fix`, `test`, `ci`, `docs`,
`chore`, `refactor`.

## 2. Remote-first workflow note

Changes land via the GitHub Contents API (file-by-file commits): each push is
its own commit and triggers CI, so a multi-file batch produces intermediate
runs. The gate is always the **final commit of the batch**; intermediate red
runs during a batch are expected and not actioned. This matches the practice
documented in the other repositories of this org.

## 3. Verified history (v1.0.0 → v1.0.1)

### v1.0.0 — initial implementation (2026-12-18)
Application factory, blueprints, models, forms, templates (Bootstrap dark
theme), Plotly dashboards/reports, CSV export. Shipped with a dependency
mismatch worth recording: the code as committed could not start —
`app/forms` import path, Werkzeug 3.x API removals, Flask 3 config key
removal, a broken template global, and a CSS filename mismatch (all
catalogued in [changelog.md](changelog.md) "Fixed").

### v1.0.1 — stabilization, tests, CI, docs (2026-12-18)
| Commit | Message | Evidence |
|---|---|---|
| (batch) | fix: repair startup-breaking bugs (forms import, url_parse, ENV key, now() template global, css path, date default); open-redirect-safe next handling | code in main after batch |
| (batch) | fix: rename app/form.py to app/forms.py | old file removed |
| (batch) | test: add pytest suite (17→18 tests), CI workflow, LICENSE, dev requirements | run 50310801078 → intermediate failures as files landed |
| (batch) | chore: add package-lock… (n/a here) / remaining test+ci files | run 50310854559 → intermediate |
| final | last file of the batch | **run [50310868058](https://github.com/Arvind826688/PersonalFinanceTracker/actions/runs/50310868058): success** — lint + 18 tests on 3.10/3.12 + factory smoke |

(Per-file commit shas for the batch: `f015cbe` `e4d3b86` `712b0ac` `52aae47`
`082aebb` `9a72071` `8d4a38a` `1397d80` `c24926c` `0811f30` `048c096` (delete)
`e3c1db3` `b7baf2f` `8eab2dc` `0c44817` `081e111` `fa34ee0` `cfae175`
`858d863`.)

### Documentation restoration (2026-12-19)
`docs:` batch adding the 22-file documentation system (plan, roadmap,
changelog, 11 specs, security/privacy/terms, research log, glossary, ADRs,
commit history, play listing) with README cross-links. Gate: same CI suite
must stay green after push.

## 4. Lessons encoded

1. **"Available" must mean runnable** — v1.0.0 shipped five startup bugs; the
   stabilization batch exists because the CI smoke check + test suite were
   added. Rule: no status claim without a CI run proving it.
2. **Count claims are test claims** — README said 17 tests; the suite has 18.
   Documentation now derives counts from the tree, not from memory
   ([research-log.md](research-log.md) correction note).
3. **Framework majors break pinned tutorials** — Werkzeug 3 / Flask 3 removals
   were the root of three of the five startup bugs; CI on a modern matrix is
   the standing guard.
4. **One batch, one description** — the final commit of a remote batch carries
   the complete message; intermediate commits are mechanical.

## 5. Documentation commits

Docs land as `docs:` commits. Docs-only batches must not touch `app/`,
`tests/`, `config.py`, or `run.py` — CI (18 tests + lint + smoke) is the
no-regression guard on every docs push ([spec-ci.md](spec-ci.md)).
