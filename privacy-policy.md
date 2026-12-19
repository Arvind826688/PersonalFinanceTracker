# Privacy Policy

**Effective date:** 2026-12-19 · **Project:** Personal Finance Tracker ("PFT")
· **Maintainer:** Arvind826688 (UnnatSystems)

## 1. Scope

This policy covers the PFT **software** (source, releases, documentation) and
the **repository** on GitHub. PFT is self-hosted software: when you run it,
you operate it — which shapes everything below.

## 2. The short version

The application stores your data **only on your machine**, in the SQLite
database it creates (`instance/app.db`). It has **no telemetry, no analytics,
no crash reporting, no ads, no third-party API calls, and no accounts or
network services beyond the server you start**. The only outbound requests a
browser makes are to CDNs for Bootstrap and Plotly JavaScript when rendering
pages.

## 3. Data the software processes (all local, all yours)

| Data | Stored where | Why |
|---|---|---|
| Username, email | `user` table | login identity |
| Password | `user` table — **salted hash only** (Werkzeug); plaintext never persisted | authentication |
| Transactions you enter | `transaction` table (amount, type, category, date, notes, UTC timestamp) | the ledger |
| Session cookie | your browser; signed with your `SECRET_KEY`; contains no personal data (just the session id) | staying logged in |
| Nothing else | — | no IPs, user agents, tracking, or logs written by the app |

**Notes on sensitivity:** transactions are financial personal data. They sit
in a plain SQLite file protected only by your machine's filesystem
permissions (the app itself has no database encryption) — see
[security.md](security.md) for the exact posture and hardening list. Back
that file up like you would a spreadsheet of the same data.

## 4. Data you generate that leaves your machine

- **CSV export** — created in your browser download flow from data already on
  your machine; nothing is uploaded anywhere.
- **Charts** — rendered from your data by JavaScript in your browser (Plotly
  loaded from CDN). Chart payloads are generated server-side from your DB and
  never sent to Plotly's servers.
- **Git/GitHub** — only if you *choose* to publish data (e.g., an issue with
  a screenshot). Don't attach real financial data to issues.

## 5. Data processed by the project's infrastructure (GitHub)

Interacting with the **repository** (issues, PRs, releases, clone) is
governed by [GitHub's Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement).
The maintainer sees standard repository activity (your GitHub identity,
issue/PR content, commit metadata). The CI pipeline runs on public code only:
`permissions: contents: read`, no secrets, no telemetry actions; it never
receives app data (it has none — the database never leaves your machine).

## 6. Your rights (GDPR/DSAR-style)

- **App data:** you are the controller and processor. Exercise rights
  directly on your machine — export (CSV), inspect (open the SQLite file),
  rectify (edit in-app), erase (delete `instance/app.db` or the checkout).
- **Repository data:** for personal data in commits/issues you've authored,
  open an issue and the maintainer will assist using GitHub's supported
  processes (e.g., commit metadata redaction via GitHub support).
- The project as a software artifact processes no personal data on behalf of
  its users, so there is no controller relationship with end users of the
  software ([research-log.md](research-log.md) R3 records the OSS-GDPR
  analysis).

## 7. Children

General-audience developer tool; no personal data is collected from anyone by
the project itself.

## 8. Changes

Material changes to this policy land as commits to this file with a new
effective date and a [changelog.md](changelog.md) note. If telemetry or any
network call were ever proposed, that is out of scope today
([plan.md](plan.md) §2) and would require a plan revision and ADR first.

## 9. Contact

Open an issue at https://github.com/Arvind826688/PersonalFinanceTracker/issues.
