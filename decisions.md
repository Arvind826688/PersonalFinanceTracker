# Decisions (Architecture Decision Records)

Significant decisions with lasting consequences, newest last. Format:
context → decision → consequences → status. Verified against the code before
recording.

---

## ADR-PFT-1: Single-user ledger; no budgets/sync/sharing features

- **Status:** Accepted (initial design; reaffirmed 2026-12-19)
- **Context:** Finance apps conventionally grow budgets, alerts, recurring
  transactions, bank sync, and household sharing. The original scope declared
  auth + transaction CRUD + dashboard/reports/CSV only.
- **Decision:** Keep the original feature set. Every "finance app usual
  suspect" not in the declared scope is out until the plan itself is revised
  ([plan.md](plan.md) §2).
- **Consequences:** (+) The codebase stays a clean Flask reference; every
  table/form/route maps to a declared requirement. (−) Feature requests
  (budgets, sync) get redirected to the plan-revision path rather than
  accepted ad hoc.
- **Related:** [roadmap.md](roadmap.md) "out of scope" section.

## ADR-PFT-2: No caching, no background jobs; request-scoped computation

- **Status:** Accepted (initial; reaffirmed)
- **Context:** Dashboard/report aggregation could be cached or precomputed.
- **Decision:** Compute per request; single-process dev server; SQLite.
- **Consequences:** (+) Zero staleness bugs; trivial correctness; fits
  personal data volumes. (−) Report path materializes the whole filtered set
  (documented in [spec-engine.md](spec-engine.md) §5); multi-worker
  deployment would need the SQLite caveats re-examined
  ([spec-delivery.md](spec-delivery.md) §4).

## ADR-PFT-3: English-only; i18n framework not wired

- **Status:** Accepted (2026-12-19, documentation pass)
- **Context:** Wiring Flask-Babel would touch every template and every
  test-asserted string now, for no current second-language user.
- **Decision:** English-only UI with contributor rules that keep future
  extraction cheap (whole-literal strings, fixed ISO dates, locale-safe
  storage) — full posture in [spec-i18n.md](spec-i18n.md).
- **Consequences:** (+) Smaller surface; tests remain the string contract.
  (−) Localization later is a MINOR-release-sized change — acceptable and
  scoped.

## ADR-PFT-4: Database migrations (PROPOSED)

- **Status:** Proposed (2026-12-19, documentation pass)
- **Context:** Schema today is created by `db.create_all()`; no migration
  tooling exists. The roadmap's first schema change (amount Float →
  Numeric(12,2), [roadmap.md](roadmap.md) §1) needs a repeatable path.
- **Proposal:** Introduce Flask-Migrate (Alembic) at the same time as the
  Numeric change; alternatively a documented one-shot migration script kept
  in-repo. Alembic preferred (standard, reviewable revisions).
- **Consequences:** (+) Safe schema evolution for real data. (−) New
  dependency + a `migrations/` directory; release checklist grows a step
  ([spec-delivery.md](spec-delivery.md) §6).
- **Decision needed from:** repo owner. No action taken in this docs pass.

## ADR-PFT-5: Ownership checks phrased as combined not-found/permission errors

- **Status:** Accepted (stabilization pass; verified in code)
- **Context:** Edit/delete on another user's transaction could return 404,
  403, or redirect-with-flash. Each leaks different amounts of information.
- **Decision:** One combined branch (`is None or owner != current_user`) →
  flash *"Transaction not found or you do not have permission to …"* →
  redirect to dashboard. Identical behavior for both cases.
- **Consequences:** (+) No existence oracle for foreign ids (IDOR-hardened);
  single code path, covered by `test_cannot_edit_another_users_transaction`.
  (−) Legitimate users who typo a URL get a slightly vaguer message — fine at
  this scale.
- **Related:** [spec-errors.md](spec-errors.md) §4.

## ADR-PFT-6: Safe-next redirect uses stdlib URL parsing

- **Status:** Accepted (stabilization pass)
- **Context:** `werkzeug.urls.url_parse` (used by historical Flask tutorials
  for safe-next logic) was removed in Werkzeug 2.4/3.x — the app broke at
  import time.
- **Decision:** `_safe_next_page()` parses with stdlib `urlparse`/`urljoin`
  and accepts **relative** targets only (any netloc or scheme ⇒ discard).
- **Consequences:** (+) No Werkzeug API coupling; equivalent protection to
  the canonical pattern. (−) None identified; behavior matches
  [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/Unvalidated_Redirects_and_Forwards_Cheat_Sheet.html) on unvalidated redirects.
- **Related:** [security.md](security.md) §4, [spec-backend.md](spec-backend.md) §4.
