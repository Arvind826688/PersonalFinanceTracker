# Terms of Service

**Effective date:** 2026-12-19 · **Project:** Personal Finance Tracker ("PFT")
· **Maintainer:** Arvind826688 (UnnatSystems)

These terms govern use of the PFT **source code, releases, and repository
services** (issues, PRs, CI). By cloning, running, or contributing to the
project, you agree to them. The code itself is licensed under the MIT License
([LICENSE](LICENSE)); these terms add repository-usage expectations and do
not narrow the license.

## 1. License grant

MIT: use, copy, modify, merge, publish, distribute, sublicense, and sell —
with the license's copyright and permission notice retained. Personal and
commercial use both permitted.

## 2. What this software is (and is not)

PFT is a **single-user, self-hosted personal finance tracker**. It is not:
bank-grade software, an audited accounting system, a backup service, or a
multi-user product. Financial data you store is protected by your machine and
the app's documented controls ([security.md](security.md)) — not by bank-grade
infrastructure. Choose your deployment accordingly.

## 3. Acceptable use

For repository services (issues, PRs, Actions):

- Be civil; no harassment, hate, or abuse ([GitHub Community Guidelines](https://docs.github.com/en/site-policy/github-terms/github-community-guidelines) as baseline).
- No spam, advertising, or off-topic issue flooding.
- **Never attach real financial data** (statements, screenshots with real
  amounts/names) to issues or PRs — sanitize first.
- No abuse of CI (mining, fuzz-DoS, orchestrated runner burn).
- No uploading malware or illegal content.

The maintainer may remove content or restrict repository features for
violations.

## 4. Contributions

- Welcome within the documented scope ([plan.md](plan.md) §2) — check
  [roadmap.md](roadmap.md) and [decisions.md](decisions.md) first.
- Contributions are licensed back to the project under MIT (standard PR
  licensing).
- You confirm you have the rights to submit what you submit.
- Conventions: [commits.md](commits.md); behavior changes need tests in the
  same change; architectural proposals go through an ADR entry first.

## 5. Warranty and liability

Per the MIT license: the software is provided **"AS IS", WITHOUT WARRANTY OF
ANY KIND**, and the authors are **not liable** for any claim or damages —
including, specifically for a finance app, **any loss or corruption of your
ledger data**. Mitigate with the backup practice documented in
[spec-delivery.md](spec-delivery.md) §5 (copy `instance/app.db`); the CSV
export is a human-readable secondary copy.

## 6. Availability

Best-effort, zero-SLA personal project. Releases are immutable tags; support
happens via issues when the maintainer has bandwidth.

## 7. Third-party services

- **GitHub** hosts the project under [GitHub's Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service).
- The **app's browser UI** loads Bootstrap and Plotly from their CDNs — those
  requests are governed by the CDN operators' terms; no app data is included
  in them (only the request itself). The application makes no other network
  calls ([privacy-policy.md](privacy-policy.md) §2).

## 8. Changes to these terms

Changes land as commits to this file with a new effective date and a
[changelog.md](changelog.md) note. Continued use of repository services after
a change constitutes acceptance; downloaded code remains under the license
(and these terms as of your download).

## 9. Contact

Open an issue at https://github.com/Arvind826688/PersonalFinanceTracker/issues.
