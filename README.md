# Flask Forge — Generate a full Flask API from your database in minutes

**Flask Forge** is a CLI that reads your database schema and generates a **production-ready Flask API**: CRUD by model, **Auth (JWT)**, **RBAC (roles/permissions)**, **OpenAPI docs (Swagger + ReDoc)**, and a **Postman collection**. It’s designed to give you a complete project you can run, iterate, and deploy in under 10 minutes.

* Generator package name: `forge` (installed in editable mode in this repo)
* Generated app folder (example): `samples/generated_api/`

---

## ✨ Features

* **Database introspection** (SQLAlchemy) → auto-detect tables, PK/FK, columns
* **CRUD generation**: one Flask blueprint per model (list/get/create/update/delete)
* **Authentication**: JWT (access/refresh), register, login, email OTP verification, password reset
* **RBAC**: roles, permissions, role-permission links, and per-route checks with `@permit("Model:action")`
* **OpenAPI/Docs**: Swagger UI + ReDoc via `flask-smorest` (ready out-of-the-box)
* **Postman**: auto-generated collection with variables and example bodies
* **Idempotent scaffolding**: won’t overwrite local changes (header hash)
* **Docker (dev)**: Postgres + Mailhog for local testing

---

## 🧩 Project layout (this repo)

```
flask-forge/
├─ pyproject.toml                 # defines 'forge' console script
├─ README.md                      # this file
├─ .env.example                   # sample env vars
├─ docker-compose.yml             # Postgres + Mailhog (dev)
├─ forge/                         # generator package
│  ├─ cli.py                      # forge quickstart / forge generate
│  ├─ config.py                   # small helpers
│  ├─ utils.py                    # auto-register blueprints
│  ├─ db/
│  │  ├─ reflection.py            # SQLAlchemy introspection + DSN normalize
│  │  └─ types.py                 # (optional) DB type → SQLA mapper
│  ├─ postman/
│  │  └─ exporters.py             # build Postman collection
│  ├─ scaffolder/
│  │  ├─ renderer.py              # Jinja rendering (Windows path-safe)
│  │  └─ writers.py               # idempotent file writer with hash header
│  └─ templates/                  # Jinja2 templates for generated code
│     ├─ app/__init__.py.j2
│     ├─ app/extensions.py.j2
│     ├─ app/config.py.j2
│     ├─ app/commands.py.j2
│     ├─ app/openapi.py.j2
│     ├─ app/common/{errors.py.j2,pagination.py.j2}
│     ├─ app/auth/{__init__.py.j2,models.py.j2,routes.py.j2,schemas.py.j2}
│     ├─ app/permissions/{__init__.py.j2,models.py.j2,policies.py.j2,seeds.py.j2}
│     └─ app/blueprints/{{ model.snake_name }}/...   # per-model CRUD templates
└─ samples/
   └─ generated_api/              # created by 'forge quickstart'
```

---

## ✅ Prerequisites

* **Python 3.10+**
* **PostgreSQL 14+** (or a running Postgres Docker service)
* **pip** and **virtualenv** (or venv)
* Optional: **Docker** (for dev Postgres + Mailhog)

---

## 🚀 Install the generator (this repo)

```bash
python -m venv .venv
# Windows PowerShell: . .\.venv\Scripts\Activate.ps1
source .venv/bin/activate
pip install -e .
```

> This registers the `forge` CLI locally.

Install dependencies (if not already):

```bash
pip install -r requirements-dev.txt  # includes runtime + dev tools
```

---

## 🧪 Spin up local services (optional)

Use Docker for a quick Postgres and Mailhog:

```bash
docker compose up -d
# Postgres: localhost:5432 (postgres/postgres)
# Mailhog UI: http://localhost:8025
```

---

## 🧰 Generate a new API project

1. **Scaffold** a clean Flask app:

```bash
forge quickstart samples/generated_api
```

This creates a minimal ready-to-run app (auth, permissions, docs, structure).

2. **Generate CRUD** by reflecting your database:

```bash
cd samples/generated_api
forge generate --dsn "postgresql+psycopg://user:pass@localhost:5432/mydb" --out .
```

> Works with:
> `postgresql+psycopg://user:pass@host:5432/db` ✅
> `postgresql://user:pass@host/db` (if driver is available)
> `postgres://user:pass@host/db` → auto-normalized to `postgresql+psycopg://...`

Install the generated API’s packages:

```bash
pip install -r requirements.txt
```

Run:

```bash
flask --app app run --port 8000 --debug
# or:
python run.py
```

---

## 🔐 Authentication & Permissions

**Auth endpoints** (under `/auth`):

* `POST /auth/register` → `{ email, password, phone? }` → creates user + sends OTP email
* `POST /auth/confirm-email` → `{ email, code }` → confirms email via OTP
* `POST /auth/login` → `{ email, password }` → returns `{ access, refresh }` JWT tokens
* `POST /auth/reset/request` → `{ email }` → sends reset token by email
* `POST /auth/reset/confirm` → `{ email, token, new_password }` → changes password
* `GET /auth/me` → (JWT required) returns current user

**JWT**: send `Authorization: Bearer <access-token>`.

**RBAC**:

* Tables: `roles`, `permissions`, `user_roles`, `role_permissions`
* Decorator: `@permit("Model:action")` (add to routes as needed)
* You can seed role/permissions via `app/permissions/seeds.py`.

---

## 📘 API Documentation

* **Swagger UI**: `http://localhost:8000/docs/swagger`
* **ReDoc**: `http://localhost:8000/docs/redoc`

By default, blueprints are registered and visible. You can switch to `flask_smorest.Blueprint` in templates to get even richer endpoint docs with request/response schemas.

---

## 📮 Postman

A Postman collection is generated as `postman_collection.generated.json` containing:

* Base variable `{{baseUrl}}` (defaults to `http://localhost:8000`)
* Example requests for each model (list, create)
* You can add an auth token as an environment variable to test protected routes.

---

## ⚙️ Environment variables

Copy and update `.env`:

```ini
FLASK_ENV=development
APP_SECRET=change-me
JWT_SECRET=change-me-too
DATABASE_DSN=postgresql+psycopg://postgres:postgres@localhost:5432/mydb

SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=no-reply@example.com

OTP_EXP_MINUTES=10
RESET_TOKEN_EXP_MINUTES=30
```

---

## 🗂️ What gets generated (structure)

```
samples/generated_api/
├─ app/
│  ├─ __init__.py                 # create_app(), register blueprints/docs/errors
│  ├─ extensions.py               # db, ma, jwt, mail, api
│  ├─ config.py                   # loads env vars
│  ├─ openapi.py                  # docs hooks
│  ├─ commands.py                 # click manage commands (create_tables)
│  ├─ common/
│  │  ├─ errors.py                # JSON error handlers
│  │  └─ pagination.py            # limit/offset pagination
│  ├─ auth/                       # User/OTP/Reset + routes (JWT)
│  └─ permissions/                # Role/Permission models + policies, seeds
├─ postman_collection.generated.json
├─ requirements.txt
└─ run.py
```

When you run `forge generate`, you’ll also get per-table blueprints under `app/blueprints/<table>/`:

* `models.py` (SQLAlchemy model shell)
* `schemas.py` (Marshmallow auto schema)
* `routes.py` (CRUD endpoints)

---

## 🧭 CLI Reference

```bash
# Create a minimal API skeleton (without model CRUD)
forge quickstart <output_dir>

# Generate CRUD for all tables from a DSN into an existing API
forge generate --dsn "<sqlalchemy_dsn>" --out <project_dir> [--include <glob>] [--exclude <glob>]
```

* `--include` / `--exclude`: comma-separated globs with `schema.table` (e.g. `public.user*,public.order*`)

**DSN examples**:

* `postgresql+psycopg://user:pass@localhost:5432/mydb` (recommended)
* `postgresql://user:pass@localhost/mydb` (if driver already configured)
* `postgres://user:pass@localhost/mydb` → **auto-normalized** to `postgresql+psycopg://...`

Install drivers if needed:

```bash
pip install "psycopg[binary]>=3.1"
# or: pip install psycopg2-binary
```

---

## 🧪 Testing (generated app)

Add tests under `tests/` and install dev deps (optional):

```bash
pip install -r requirements-dev.txt
pytest -q
```

---

## 🛠️ Tips & Customization

* **Auto-register model blueprints**: the app bootstraps `app/blueprints/*/routes.py` automatically (each exposes a `bp` blueprint).
* **Extend RBAC checks**: add `@permit("Model:create")`, etc., to generated routes or use a global policy.
* **Stronger OpenAPI**: switch CRUD templates to smorest blueprints (`from flask_smorest import Blueprint`) and annotate with `@bp.arguments`, `@bp.response` for rich docs.
* **Migrations**: for schema evolution post-generation, add **Alembic** to the generated project.

---

## 🐛 Troubleshooting

**1) Windows: `TemplateNotFound: app\commands.py.j2`**
Cause: Windows backslashes in template paths.
Fix: `renderer.py` uses `as_posix()` internally. Ensure you’ve updated to the provided version. Reinstall:

```bash
pip install -e .
```

**2) `NoSuchModuleError: sqlalchemy.dialects:postgres`**
Cause: DSN like `postgres://...` (invalid dialect).
Fix: use `postgresql+psycopg://...` or rely on auto-normalize in `reflection.py`.

**3) `psycopg` not installed / cannot connect**
Fix:

```bash
pip install "psycopg[binary]>=3.1"
# verify DB:
psql -h localhost -p 5432 -U user -d mydb -c "select 1"
```

**4) SMTP errors during emails**
In dev, failures are logged but won’t crash the app. Use Mailhog (`docker compose up`) and set:

```
SMTP_HOST=localhost
SMTP_PORT=1025
```

**5) 403 Forbidden on CRUD routes**
JWT missing/expired or RBAC policy denies. Send `Authorization: Bearer <access>` and ensure your claims include needed permissions, or relax checks during dev.

---

## 🗺️ Roadmap

* Rich filter generation (eq/ilike/in/range) per column
* Test generation (unittest/pytest) per resource
* Client SDK generation (Python/TypeScript) from OpenAPI
* Policy engine integration (Oso/Casbin) as an option
* Multi-DB backends (MySQL/SQLite) and richer type mapping

---

## 🤝 Contributing

* Use `ruff` + `black` + `mypy` for linting/formatting/types.
* Keep templates small and composable.
* Prefer idempotent generators; don’t clobber user edits.

---

## 📄 License

MIT (adapt as needed).

---

## 🧭 Quickstart cheatsheet

```bash
# 1) Install generator
python -m venv .venv
source .venv/bin/activate           # Windows: . .\.venv\Scripts\Activate.ps1
pip install -e .

# 2) Optional: bring up dev services
docker compose up -d

# 3) Scaffold a project
forge quickstart samples/generated_api

# 4) Generate CRUD from DB
cd samples/generated_api
forge generate --dsn "postgresql+psycopg://user:pass@localhost:5432/mydb" --out .

# 5) Run the API
pip install -r requirements.txt
flask --app app run --port 8000 --debug

# Docs:
#   Swagger → /docs/swagger
#   ReDoc   → /docs/redoc
```#   F l a s k - f o r g e  
 