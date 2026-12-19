# Research Log

Sources consulted and findings applied during the documentation restoration
(2026-12-18/19). Format: what was researched → what was learned → where it
landed.

## R1 — Flask configuration & session security (authoritative)

**Sources:**
- [Flask – Configuration Handling](https://flask.palletsprojects.com/en/stable/config/) (fetched in full)

**Findings applied:**
- Session cookie defaults: `SESSION_COOKIE_HTTPONLY=True` by default;
  `SESSION_COOKIE_SECURE=False` and `SAMESITE=None` by default — so the
  security doc can state precisely which flags are safe-by-default and which
  need deployment hardening ([security.md](security.md) §3).
- `SECRET_KEY_FALLBACKS` (Flask 3.1) = supported key rotation without killing
  sessions — recorded as the rotation mechanism in
  [security.md](security.md) §3 and the roadmap session-hardening item.
- `TRUSTED_HOSTS` (Flask 3.1) for host-header validation — added to the
  hosted-deployment table.
- Config-as-classes + factory pattern is the canonical approach — confirms
  the existing `config.py`/`create_app` structure is conventional
  ([spec-backend.md](spec-backend.md) §5).
- `PERMANENT_SESSION_LIFETIME` default = 31 days — the remember-me lifetime
  fact behind the roadmap tightening item.

## R2 — Money as Float vs Decimal

**Sources:**
- [Stack Overflow – SQLAlchemy money amount precision](https://stackoverflow.com/questions/69397131/sqlalchemy-money-amount-precision-based-on-currency)
- [GeeksforGeeks – Decimal vs Double vs Float in MySQL](https://www.geeksforgeeks.org/big-data/hadoop-architecture/)
- [SQLAlchemy 2.0 Type Hierarchy](https://docs.sqlalchemy.org/en/20/core/type_basics.html)

**Findings applied:**
- Binary floats cannot represent 0.1/0.2 exactly; sums accumulate error —
  ledger amounts belong in exact `Numeric/Decimal` types. This converts the
  code comment ("Consider db.Numeric") into a researched roadmap item with a
  migration plan ([roadmap.md](roadmap.md) §1; analysis in
  [spec-data.md](spec-data.md) §1 and [spec-engine.md](spec-engine.md) §3).
- Numeric(12,2) sizing rationale: 10 integer digits + 2 cents covers personal
  ledgers without overflow.

## R3 — Privacy obligations for self-hosted/OSS apps

**Sources:**
- [TermsFeed – Will GDPR affect open-source projects?](https://www.termsfeed.com/blog/gdpr-open-source/)
- [FreePrivacyPolicy – Open-source projects and GDPR](https://www.freeprivacypolicy.com/blog/open-source-projects-gdpr/)
- [GDPR.eu – privacy notice guidelines](https://gdpr.eu/privacy-notice/)

**Findings applied:**
- Obligations attach to processing activities; a self-hosted app whose
  operator is the user makes the user controller+processor — the privacy
  policy states this split (app data vs. repository infrastructure) and
  avoids pretending SaaS-style controller duties
  ([privacy-policy.md](privacy-policy.md) §3, §6).
- Privacy-notice content elements (what/where/why/retention/contact) shaped
  the policy's table structure.

## R4 — Session management & authentication standards

**Sources:**
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) (fetched in full)
- [Flask-Login docs](https://flask-login.readthedocs.io/) + [session protection reference](https://deepwiki.com/maxcountryman/flask-login/3.2-session-protection)
- [Flask security hardening guide (CSRF, sessions, headers)](https://safeguard.sh/resources/blog/secure-flask-applications-guide)

**Findings applied:**
- Session ID entropy ≥64 bits, HttpOnly/Secure/SameSite attribute rules, idle
  + absolute timeouts, session-ID renewal on privilege change — mapped to
  implemented vs. gap in [security.md](security.md) §2/§6 (Flask's signed
  cookie + random session id satisfies the entropy property).
- Flask-Login `session_protection = "strong"` invalidates sessions on
  identity/UA change — concrete roadmap mechanism (roadmap §3).
- Login rate limiting + lockout as the standard brute-force control —
  roadmap §2 with a no-Redis, single-process design note.

## R5 — CSRF & SameSite in modern browsers

**Sources:**
- [Safeguard.sh – Flask CSRF/session/headers guide](https://safeguard.sh/resources/blog/secure-flask-applications-guide)
- [Medium – CSRF and SameSite cookies](https://medium.com/@yossefmohamedsalah2001/cross-site-request-forgery-csrf-the-silent-account-takeover-930d6a69e9bc)

**Findings applied:**
- Modern browsers default to `SameSite=Lax` behavior, but Flask's explicit
  config is `None` — "explicit Lax" is therefore a documented hardening item
  rather than an assumed default ([security.md](security.md) §3).
- Flask-WTF's token + POST-only mutations is the defense-in-depth pair; the
  app already has both — verified rather than assumed.

## R6 — Plotly embedding safety

**Sources:**
- [Plotly – Interactive HTML Export](https://plotly.com/python/interactive-html-export/) ("insert Plotly output into HTML templates via Jinja2")

**Findings applied:**
- `pio.to_html(full_html=False)` fragments are the sanctioned embedding path;
  the `| safe` usage on the chart fragment is therefore by-design — documented
  in [spec-visual.md](security §5 cross-ref) and
  [security.md](security.md) §5, with the boundary that user data enters as
  serialized JSON, not HTML.

## R7 — Changelog/versioning & repo standards

**Sources:**
- [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) · [SemVer](https://semver.org/spec/v2.0.0.html)
- [Make a README](https://www.makeareadme.com/) · [GitHub repo best practices](https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories)

**Findings applied:**
- Keep a Changelog structure retro-applied to the real v1.0.0 → v1.0.1
  history ([changelog.md](changelog.md)); the CSV header declared a de-facto
  interface in the compatibility policy ([spec-delivery.md](spec-delivery.md) §7).

## Accuracy correction captured by this restoration

- The pre-existing README said "17 pytest cases"; the actual suite is **18**
  (9 auth + 9 transactions — counted from the test files). Corrected in
  [README.md](README.md) and [spec-ci.md](spec-ci.md) §3, and logged here as
  the kind of verified-vs-claimed distinction this documentation system
  maintains.

## Open questions raised (tracked, not decided)

1. Alembic/Flask-Migrate introduction for the Numeric migration —
   [decisions.md](decisions.md) ADR-PFT-4 (proposed).
2. Lockfile-style pinning (pip-tools/uv) for reproducible installs —
   candidate in [spec-ci.md](spec-ci.md) §6 bucket.
