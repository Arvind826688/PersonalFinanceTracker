# Spec — Delivery (spec-delivery)

Packaging, deployment, release process, and environments.

## 1. Packaging shape

| Aspect | Value |
|---|---|
| Distribution | source repository (clone & run) — the declared delivery form |
| Entry point | `python run.py` (dev server) |
| Dependencies | pinned with `>=` floors in `requirements.txt` (runtime) + `requirements-dev.txt` (pytest, flake8) |
| Python | 3.10–3.12 (CI matrix) |
| Database | SQLite file created on first run; zero external services |

Not a wheel/sdist today — the app is a runnable project, not a library. If
that ever changes (e.g. packaging for a homelab image), packaging metadata
(`pyproject.toml`) would be introduced then; it is not required by the
declared scope ([decisions.md](decisions.md) ADR-PFT-2).

## 2. Runtime requirements

| Requirement | Notes |
|---|---|
| Python + pip | only tooling needed |
| Outbound internet (first render) | Bootstrap CSS/JS + Plotly.js from CDN — the app itself makes no outbound calls |
| Write access to `instance/` | SQLite file + temp artifacts |
| `.env` (optional locally) | `SECRET_KEY` for anything beyond throwaway dev |

## 3. Configuration & secrets

- `config.py` loads `.env` via python-dotenv; keys documented in
  [spec-start.md](spec-start.md) §2.
- **SECRET_KEY discipline:** the dev fallback (`'you-will-never-guess'`) is
  fine only for throwaway data. For any persistent use, set a real key
  (`python -c 'import secrets; print(secrets.token_hex())'`); rotation via
  Flask's `SECRET_KEY_FALLBACKS` is documented in
  [security.md](security.md) §3.
- `.env` is gitignored; `.env.example` documents the shape.

## 4. Deployment patterns (documented options, not shipped artifacts)

| Pattern | Fit | Notes |
|---|---|---|
| Laptop / local dev (primary) | `python run.py` | debug=True, HTTP, localhost |
| Homelab box behind reverse proxy | gunicorn + nginx/caddy | **must**: set real SECRET_KEY, terminate TLS at proxy, then enable `SESSION_COOKIE_SECURE`, restrict `TRUSTED_HOSTS`; see [security.md](security.md) §3 |
| Container | trivial (python-slim + pip install) | mount `instance/` as a volume for DB persistence; not shipped (scope) |
| Multi-worker | possible but read the caveats | SQLite handles concurrent reads; writes serialize; the in-memory rate limiter on the roadmap assumes one process — revisit then |

The project ships no Dockerfile/systemd unit deliberately
([plan.md](plan.md) §2) — the table above is guidance, committed as docs.

## 5. Backup & restore

- **Backup:** stop the app (or accept momentary inconsistency), copy
  `instance/app.db`. Single file = single artifact.
- **Restore:** replace the file, start the app.
- **Export-level backup:** `/export/csv` gives a human-readable ledger copy
  (import tooling is a roadmap item, [roadmap.md](roadmap.md) §5).

## 6. Release process (checklist)

1. All changes land via reviewed commits; CI green on main
   ([spec-ci.md](spec-ci.md)).
2. [changelog.md](changelog.md) updated (Keep a Changelog) with date +
   compare link.
3. README status line/badges refreshed if behavior changed.
4. GitHub release published (tags `vX.Y.Z`) with notes from the changelog.
5. Topics/docs cross-links verified.

Current releases: v1.0.0 (initial), v1.0.1 (stabilization + test suite +
CI + docs). See [commits.md](commits.md) for the underlying history.

## 7. Compatibility policy

- Python floor moves only with a changelog note and CI matrix update.
- Template/flash-message strings are user-facing; renaming them requires
  updating the tests that assert them in the same change
  ([spec-errors.md](spec-errors.md) §6).
- The CSV export header is a de-facto interface (import feature will bind to
  it) — changes are breaking and need a MINOR bump + migration note.

## 8. Teardown / uninstall

Delete the checkout; delete `instance/app.db` if you want the data gone.
No services, no registry entries, no scheduled jobs exist.
