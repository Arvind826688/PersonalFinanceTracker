# Spec — Backend Services, Routes & Configuration (spec-backend)

The Flask application's surfaces: routes, forms, auth flow, and configuration.

## 1. Application factory & wiring

`create_app(config_class=Config)` in `app/__init__.py`:
1. Creates `Flask(__name__, instance_relative_config=True)`.
2. Initializes `SQLAlchemy` and `LoginManager` (`login_view='auth.login'`).
3. Registers blueprints: `auth` (prefix `/auth`), `main` (root).
4. `login_manager.user_loader` → `db.session.get(User, int(user_id))`.
5. Context processor injects `current_year` to every template.
6. `db.create_all()` inside an app context.
7. `TestingConfig` short-circuits DB to in-memory and disables CSRF.

`run.py` builds the app, exposes a shell context (`db`, `User`,
`Transaction`), and runs `app.run(debug=True)` in `__main__`.

## 2. Route map

| Method | Path | Auth | Purpose | On success |
|---|---|---|---|---|
| GET | `/auth/login` | public | sign-in form | 200 (redirects to `/` if already authed) |
| POST | `/auth/login` | public | authenticate | 302 → `next` (relative) or dashboard |
| GET | `/auth/logout` | login | end session | 302 → dashboard (login page after redirect) |
| GET/POST | `/auth/register` | public | create account | 302 → login (flash) |
| GET | `/`, `/index` | login | dashboard | 200 |
| GET/POST | `/add_transaction` | login | create entry | 302 → dashboard |
| GET/POST | `/edit_transaction/<id>` | login | edit own entry | 302 → dashboard |
| POST | `/delete_transaction/<id>` | login | delete own entry | 302 → dashboard |
| GET/POST | `/reports` | login | filtered analytics | 200 |
| GET | `/export/csv` | login | CSV of filtered set | 200 `text/csv` attachment |
| GET | `/test/` | public | factory sanity route | 200 (dev leftover, harmless) |

Write ops accept **POST only** for mutations; edit/delete enforce
`transaction.owner == current_user` or flash + redirect (never leak
existence) — see [spec-errors.md](spec-errors.md) §4.

## 3. Forms (`app/forms.py`)

| Form | Fields & validators |
|---|---|
| `LoginForm` | username (DataRequired), password (DataRequired), remember_me (bool), submit |
| `RegistrationForm` | username 3–64 + uniqueness validator; email (Email) + uniqueness; password ≥6; password2 = EqualTo(password) |
| `TransactionForm` | type Select{expense,income}; category ≤50; amount FloatField; date DateField(default today); notes ≤200 optional |
| `FilterForm` | start/end DateFields optional; type Select{all,income,expense}; category optional ≤50 |

All forms carry CSRF via `form.hidden_tag()` in templates. Category
suggestions come from a `<datalist>` in the template (UI-level hint only;
free text stays valid by design).

## 4. Auth flow details

- **Login:** user lookup by username → `check_password` (Werkzeug hash) →
  `login_user(user, remember=form.remember_me.data)` → safe `next` redirect.
- **Safe next:** `_safe_next_page()` accepts only relative targets —
  `urlparse(next).netloc != '' or scheme != ''` → discard (open-redirect
  defense; the historical `werkzeug.urls.url_parse` dependency was replaced
  with stdlib `urlparse` during stabilization).
- **Logout:** `login_required` + `logout_user()`; session cookie cleared by
  Flask.
- **Session lifecycle:** Flask's signed cookie session (SECRET_KEY);
  remember-me uses `PERMANENT_SESSION_LIFETIME` (default 31 days —
  tightening is on the [roadmap](roadmap.md) §3).

## 5. Configuration (`config.py`)

```python
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('SQLALCHEMY_DATABASE_URI') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
```

- `.env` is loaded via python-dotenv (keys in [spec-start.md](spec-start.md) §2).
- The dev fallback SECRET_KEY is deliberate for zero-config local runs and is
  loudly documented as non-production — rotation guidance in
  [security.md](security.md) §3.
- Config-as-classes matches the canonical Flask pattern
  ([Flask config docs](https://flask.palletsprojects.com/en/stable/config/)).

## 6. Analytics integration (backend view)

- Dashboard/report queries aggregate in SQL (`db.func.sum`, `group_by`),
  convert to `pandas.DataFrame`, then `plotly.express` renders
  `pio.to_html(..., include_plotlyjs='cdn')` — the Plotly JS loads from CDN
  only when a chart exists.
- Charts are server-generated HTML fragments inserted with `| safe`; the
  fragment embeds Plotly's own JSON payload — user strings (categories) pass
  through Plotly's serialization, and templates escape all other fields;
  injection analysis in [security.md](security.md) §5.
- No background jobs, no caching layer, no external services — request-scoped
  computation only ([decisions.md](decisions.md) ADR-PFT-2).

## 7. Process model

Single-process WSGI (Flask dev server) by design. SQLite + local session
storage + in-memory rate-limits-on-roadmap all assume one process; a
multi-worker deployment (gunicorn) is documented as the deployment boundary
in [spec-delivery.md](spec-delivery.md) §5 and drives the SQLite→Postgres
consideration there.
