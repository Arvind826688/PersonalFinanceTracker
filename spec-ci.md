# Spec — CI (spec-ci)

Continuous integration design and definition of green.

## 1. Pipeline (`.github/workflows/ci.yml`)

```yaml
triggers:  push → main, pull_request → main, workflow_dispatch
permissions: contents: read          # least privilege

jobs:
  test (matrix: python 3.10, 3.12, fail-fast: false)
    - checkout
    - setup-python
    - install: requirements.txt + requirements-dev.txt
    - Lint:              flake8 app/ tests/ config.py run.py --max-line-length=100
    - Tests:             pytest -v
    - App factory smoke: create_app(TestingConfig) → GET /auth/login == 200
```

Latest green run: [50310868058](https://github.com/PersonalFinanceTracker/actions/runs/50310868058)
— both matrix jobs success (run alongside the v1.0.1 stabilization batch).

## 2. Gates and why each exists

| Gate | Catches | Local equivalent |
|---|---|---|
| flake8 (100 cols) | unused imports, long lines (the 17-over-long lines in the original routes were the motivation) | same command locally |
| pytest ×{3.10, 3.12} | version-specific behavior (SQLAlchemy/Werkzeug/Flask majors moved under these versions) | `pytest -v` |
| App-factory smoke | factory/config wiring breaks that tests can mask when they import pre-built apps | `python -c "from app import create_app; ..."` |

## 3. Test portfolio in CI (18 tests)

| File | Count | Coverage |
|---|---|---|
| `tests/test_auth.py` | 9 | pages render; registration creates + enforces uniqueness/password match; login success/wrong-password/unknown-user; logout; already-authed redirect |
| `tests/test_transactions.py` | 9 | login wall; add; dashboard aggregation; edit + normalization; cross-user edit denial; delete; reports render; type filter; CSV export |

Fixtures (`tests/conftest.py`): per-test app factory on `TestingConfig`
(in-memory SQLite, CSRF disabled), test client, and a pre-created `alice`
user with a `login()` helper. No sockets, no sleeps — deterministic by
construction.

## 4. CI design decisions

- **fail-fast: false** — both Python versions always report.
- **CSRF disabled only in tests** — `TestingConfig` is a distinct class, so
  the production `Config` keeps protection on; a config leak would be visible
  in review.
- **Smoke check hits a real route** — exercises routing, templates, and
  extensions beyond import-time success.
- **No deployment job** — releases are manual tags ([spec-delivery.md](spec-delivery.md) §6).
- **No secrets** — `permissions: contents: read`; nothing to leak.

## 5. Hygiene rules

1. Main stays green; a red main is fixed or reverted first.
2. Docs-only pushes must keep the suite green (docs live beside code; CI is
   the no-regression guard).
3. New features arrive with their tests in the same batch
   ([commits.md](commits.md)); CI failing on a feature PR is expected until
   both land.
4. Dependabot-style dependency bumps: welcome for dev deps; runtime bumps get
   a test run before merge (requirements use `>=` floors).

## 6. Extending CI (proposed, not promised)

| Candidate | Value | Cost |
|---|---|---|
| `pytest --cov` gate | visibility on route coverage | pytest-cov dep |
| `pip-audit` step | dependency CVE scanning (matches the security posture once hosted) | extra step |
| mypy (soft) | type drift catch | annotations don't exist yet — larger change |

Tracked on the [roadmap](roadmap.md) maintenance bucket; none required today.
