# REMOTE DATABASE SETUP — Paradise Restaurant Management System

**Purpose:** Prepare the existing FastAPI + MySQL application for remote
(MySQL 8) database deployment without modifying the local database,
removing features, or changing the architecture.

**Status:** Documentation only. No cloud database is provisioned, no data
is migrated, and no credentials are changed by this file.

---

## 1. Current database architecture

| Item | Value |
|------|-------|
| Engine | MySQL 8 |
| Dialect | `mysql+pymysql` (SQLAlchemy + PyMySQL) |
| Local host | `localhost` |
| Local database | `restaurant_db` |
| Local user | `root` |
| Connection pooling | `pool_pre_ping=True`, `pool_recycle=300` |
| SSL | Not configured locally (optional, added in `database.py`) |

### Tables (15)

`menu`, `orders`, `order_headers`, `users`, `customers`, `reservations`,
`inventory`, `reviews`, `waste`, `payments`, `restaurant_tables`,
`restaurant_events`, `settings`, `staff`, `suppliers`,
plus `menu_customizations` and `payment_webhook_events`.

### Relationships (key FKs)

- `orders.order_id` → `order_headers.id` (SET NULL, nullable)
- `orders.user_id` → `users.id` (SET NULL)
- `order_headers.user_id` → `users.id` (SET NULL)
- `order_headers.table_id` → `restaurant_tables.id` (SET NULL)
- `reservations.user_id` → `users.id` (SET NULL)
- `reviews.user_id` → `users.id` (SET NULL)
- `payments.order_id` → `order_headers.id` (RESTRICT)
- `menu_customizations.menu_id` → `menu.id` (CASCADE)
- `menu_customizations.inventory_id` → `inventory.id` (RESTRICT)

No Alembic migrations. Schema changes are applied manually via
`backend/migrations.py` (`apply_missing_columns()`), which only adds
missing columns and never drops or alters existing data.

---

## 2. Required environment variables

All values go in `backend/.env` (local) or the deployment platform's
environment variable store (Vercel / Render). **Never print or commit
secret values.**

| Variable | Required | Purpose | Example (structure only) |
|----------|----------|---------|--------------------------|
| `DATABASE_URL` | Yes (or DB_* below) | Full SQLAlchemy connection string | `mysql+pymysql://user:pass@host:port/db` |
| `DB_USER` | Yes if no `DATABASE_URL` | MySQL username | `root` |
| `DB_PASSWORD` | Yes if no `DATABASE_URL` | MySQL password | *(set in .env only)* |
| `DB_HOST` | Yes if no `DATABASE_URL` | Remote MySQL host | `host.provider.com` |
| `DB_NAME` | Yes if no `DATABASE_URL` | Database name | `restaurant_db` |
| `SECRET_KEY` | Yes | JWT signing key (32-byte hex) | *(generate, set in .env only)* |
| `CORS_ORIGINS` | Yes (production) | Comma-separated allowed frontend origins | `https://your-frontend.vercel.app` |
| `ENVIRONMENT` | No | `development` \| `production` | `production` |
| `DB_SSL_MODE` | No (remote) | `disabled` \| `preferred` \| `required` \| `verify-ca` \| `verify-full` | `required` |
| `DB_SSL_CA` | No (with verify-ca/verify-full) | Path to CA certificate PEM | `/path/to/ca.pem` |
| `PAYMENT_MODE` | No | `development` \| `test` \| `live` \| `disabled` | `development` |
| `PAYMENT_PROVIDER` | No | `development` \| `razorpay` | `development` |
| `ALLOW_LIVE_PAYMENTS` | No | `true` \| `false` | `false` |
| `RAZORPAY_KEY_ID` | No | Razorpay key (test/live only) | *(set only if integrating)* |
| `RAZORPAY_KEY_SECRET` | No | Razorpay secret (test/live only) | *(set only if integrating)* |
| `RAZORPAY_WEBHOOK_SECRET` | No | Razorpay webhook secret | *(set only if integrating)* |

### Precedence

`backend/database.py` uses `DATABASE_URL` if present. Otherwise it builds
the URL from `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_NAME`. The
default `DB_HOST` is `localhost`; override it for remote deployments.

---

## 3. Remote MySQL readiness

### What already works

- `DATABASE_URL` connection string (full control over host, port, user)
- Individual `DB_HOST` override (default `localhost`, changeable via env)
- Connection pooling with `pool_pre_ping` and `pool_recycle`
- `create_engine` accepts `connect_args` for SSL (added in this phase)

### What is needed for remote/cloud MySQL

1. **Provision a remote MySQL 8 instance** (Aiven, AWS RDS, Azure Database
   for MySQL, Railway, etc.). Do NOT do this without explicit approval.
2. **Obtain the connection string** (host, port, user, password, database).
3. **Set `DATABASE_URL`** (or `DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_NAME`)
   in the deployment environment.
4. **Enable SSL if the provider requires it** — set `DB_SSL_MODE=required`
   (or `verify-ca`/`verify-full` with `DB_SSL_CA` pointing to the provider's
   CA certificate).
5. **Set `CORS_ORIGINS`** to the production frontend URL so the browser
   can call the backend API.
6. **Set `SECRET_KEY`** — the backend refuses to start without it.

### SSL support (added)

`backend/database.py` now reads `DB_SSL_MODE` and `DB_SSL_CA`:

- `DB_SSL_MODE=disabled` (default) — no SSL; identical to previous behavior
- `DB_SSL_MODE=preferred` — use TLS if the server supports it
- `DB_SSL_MODE=required` — require TLS
- `DB_SSL_MODE=verify-ca` — require TLS and verify server CA cert
- `DB_SSL_MODE=verify-full` — require TLS, verify CA and hostname
- `DB_SSL_CA` — path to CA certificate PEM file (for verify modes)

When no SSL vars are set, `connect_args` is empty and local development
is completely unaffected.

---

## 4. Safe database migration procedure

**Do not execute any of these steps without approval.** This is the
documented procedure only.

### Option A: mysqldump export + import (recommended)

1. Export local schema and data (structure + records):
   ```bash
   mysqldump -u root -p restaurant_db > restaurant_db_export.sql
   ```
2. Create the target database on the remote MySQL instance.
3. Import the dump into the remote database:
   ```bash
   mysql -u <remote_user> -p -h <remote_host> <remote_db> < restaurant_db_export.sql
   ```
4. Verify row counts match between source and target.

### Option B: SQLAlchemy-based copy

Use `backend/migrations.py` (`apply_missing_columns()`) on the remote
database after the base schema exists, to add any columns defined in
`models.py` but missing from the remote tables. This only adds columns;
it never drops or modifies data.

### Safety rules

- Never run `DROP`, `DELETE`, `TRUNCATE`, or `RESET` against the
  production database.
- Never modify existing table records unless explicitly required.
- Back up the local `restaurant_db` before any export or migration.
- Test the remote connection locally before pointing deployment at it.

---

## 5. SSL configuration

Cloud MySQL providers typically require TLS. Obtain the provider's CA
certificate (often downloadable from the provider console) and set:

```env
DB_SSL_MODE=required
DB_SSL_CA=/path/to/provider-ca.pem
```

If the provider uses certificate verification with hostname checking:

```env
DB_SSL_MODE=verify-full
DB_SSL_CA=/path/to/provider-ca.pem
```

For local development, leave `DB_SSL_MODE` unset (defaults to `disabled`).

---

## 6. Connection testing commands

Run from the `backend/` directory. These are read-only and do not modify
data.

### Test that the backend imports and compiles

```bash
python -m py_compile *.py ml/*.py
python -c "from routes import auth, menu, orders, reservation, customers, inventory, kitchen, analytics, ai, settings, dashboard, users, reviews, suppliers, staff, waste, tables, customer_bill, payments; print('ALL 20 MODULES IMPORTED OK')"
```

### Test database connectivity (read-only)

```bash
python -c "
from database import engine
from models import Menu
from sqlalchemy.orm import Session
db = Session(bind=engine)
items = db.query(Menu).all()
print(f'Menu items: {len(items)}')
print('DB connection OK')
"
```

### Test health endpoint (after backend is running)

```bash
curl https://your-backend.vercel.app/health
```

Expected: `{"status":"healthy"}`

---

## 7. Deployment configuration

### Backend environment variables (Vercel)

Set these in the Vercel project settings for the backend function:

- `DATABASE_URL` — remote MySQL connection string (required)
- `SECRET_KEY` — JWT signing key (required)
- `CORS_ORIGINS` — production frontend origin (required)
- `ENVIRONMENT=production`
- `PAYMENT_MODE=development` (or `test` with Razorpay keys)
- `ALLOW_LIVE_PAYMENTS=false`
- `DB_SSL_MODE=required` (if remote MySQL requires TLS)
- `DB_SSL_CA` — only if using `verify-ca` or `verify-full`

### Frontend environment variables (Vercel)

- `VITE_API_URL` — production backend URL (required)

### `vercel.json` (root)

The existing `vercel.json` routes `/api/*` and `/auth/*` to
`api/index.py`, which imports `from backend.main import app`. The
backend reads all configuration from environment variables, so no code
change is needed for Vercel routing.

### `render.yaml` (Render.com, alternative)

If deploying to Render instead of Vercel, `render.yaml` already defines
both backend and frontend services with the correct environment variable
declarations.

---

## 8. Rollback procedure

If a remote deployment fails:

1. Revert `backend/.env` to use `DB_HOST=localhost` (or unset
   `DATABASE_URL`) so the backend points back to the local MySQL.
2. Restart the local backend.
3. Verify local functionality: menu query, login, order placement.
4. Do NOT modify or delete any data in the remote or local database.
5. Re-attempt remote deployment only after the blocker is resolved.

---

## 9. Remaining deployment blockers (pre-approval)

| Blocker | Severity | Resolution |
|---------|----------|------------|
| Remote MySQL not provisioned | Critical | Provision MySQL 8 instance (approval required) |
| `DATABASE_URL` not set | Critical | Set in deployment env after DB is provisioned |
| `CORS_ORIGINS` empty | High | Set to production frontend URL |
| `SECRET_KEY` must be set in deployment env | High | Generate and set in deployment env |
| Branch `fix/production-deployment` not merged to `main` | Critical | Merge before deploying |
| Default passwords (`password123`) | High | Rotate on first production deploy |
| `DB_USER=root` | Medium | Create dedicated app user with minimal privileges |
| No automated tests | Medium | Add pytest + frontend tests before production |
| No `/health` DB connectivity check | Low | Current `/health` returns static `{"status":"healthy"}` |

---

## 10. Files changed in this phase

- `backend/database.py` — added optional SSL support (`DB_SSL_MODE`,
  `DB_SSL_CA`, `connect_args`). Backward compatible; no behavior change
  when SSL vars are unset.

No database tables, records, or existing features were modified.
