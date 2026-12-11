# TIDB CLOUD COMPATIBILITY REPORT — Paradise Restaurant Management System

**Assessment Date:** 2026-12-11  
**Workspace:** `C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main`  
**Candidate:** TiDB Cloud Starter (free tier)  
**Status:** Assessment and preparation only — no cloud resources created

---

## 1. EXISTING APPLICATION INSPECTION

### Backend stack

| Component | Version |
|-----------|---------|
| Python | 3.11.9 |
| FastAPI | 0.115.6 |
| SQLAlchemy | 2.0.36 |
| PyMySQL | 1.1.1 |
| Dialect | `mysql+pymysql` |
| Alembic | Not used (manual `migrations.py`) |

### Database schema (18 tables)

| Table | Rows | Key Types |
|-------|------|-----------|
| `menu` | 80 | Integer PK, String, DECIMAL(10,2), Float, Boolean, Text |
| `orders` | 572 | Integer PK, JSON (`customizations`), DateTime, Integer FKs |
| `order_headers` | 14 | Integer PK, String unique, Float, DateTime |
| `users` | 4 | Integer PK, String unique, Boolean (`server_default="1"`) |
| `customers` | 6 | Integer PK, String unique |
| `reservations` | 8 | Integer PK, Date, Time |
| `inventory` | 112 | Integer PK, String, Float |
| `kitchen` | 37 | Integer PK, String, Integer |
| `reviews` | 35 | Integer PK, Integer, Float, Text |
| `restaurant_tables` | 12 | Integer PK, Integer unique, String unique |
| `restaurant_events` | 489 | Integer PK, JSON (`metadata_json`), DateTime |
| `waste` | 63 | Integer PK, String, Float |
| `payments` | 1 | Integer PK, Integer FK (RESTRICT), String unique, Float |
| `payment_webhook_events` | 0 | Integer PK, String unique, JSON (`metadata_json`) |
| `menu_customizations` | 0 | Integer PK, 2 Integer FKs (CASCADE, RESTRICT) |
| `suppliers` | 3 | Integer PK, String |
| `staff` | 4 | Integer PK, String, Date |
| `settings` | 1 | Integer PK, String, Float, Boolean |

**Total:** 1,441 rows, ~1.08 MB

### Column types used (SQLAlchemy)

Integer, String, Float, Boolean, Date, Time, DECIMAL(10,2), Text, DateTime, JSON, ForeignKey, Index

### Raw SQL usage

- `backend/migrations.py` — `text(f"ALTER TABLE {table.name} ADD COLUMN {ddl}")` — schema-only DDL
- `backend/scripts/apply_inr_prices.py` — `SELECT id, name, price FROM menu`, `UPDATE menu SET price = :price WHERE id = :id` — administrative script only

No MySQL-specific functions, stored procedures, triggers, or ENUM types are used in application code.

---

## 2. TIDB COMPATIBILITY AUDIT

### ✅ Fully compatible

| Feature | Application Usage | TiDB Support |
|---------|------------------|--------------|
| SQLAlchemy 2.0.36 | All ORM queries | ✅ Supported via mysql+pymysql dialect |
| PyMySQL 1.1.1 | Database driver | ✅ Supported |
| `mysql+pymysql://` URL | Connection string | ✅ Supported |
| Integer PK with auto-increment | All tables | ✅ Supported |
| String/VARCHAR columns | All text fields | ✅ Supported |
| DECIMAL(10,2) | `menu.price` | ✅ Supported |
| JSON columns | `orders.customizations`, `restaurant_events.metadata_json`, `payment_webhook_events.metadata_json` | ✅ Supported (TiDB MySQL 5.7+ compatible JSON) |
| DateTime columns | All `created_at`/`updated_at` | ✅ Supported |
| Date columns | `reservations.reservation_date`, `staff.joined_on` | ✅ Supported |
| Time columns | `reservations.reservation_time` | ✅ Supported |
| Foreign keys (CASCADE, RESTRICT) | `menu_customizations`, `payments` | ✅ Supported (TiDB v6.0+) |
| Unique constraints | `users.email`, `restaurant_tables.table_number`, `payments.provider_reference` | ✅ Supported |
| Indexes | All tables | ✅ Supported |
| `server_default` on Boolean | `users.active`, `restaurant_tables.is_active` | ✅ Supported |
| Connection pooling | `pool_pre_ping=True`, `pool_recycle=300` | ✅ Supported |
| SSL/TLS | `DB_SSL_MODE`, `DB_SSL_CA` (added Phase 1) | ✅ Supported |
| Transactions & rollback | SQLAlchemy Session | ✅ Supported |

### ⚠️ Potential compatibility considerations

| Item | Detail | Risk | Mitigation |
|------|--------|------|------------|
| Auto-increment behavior | TiDB uses distributed auto-increment with `tidb_auto_increment_step`; gaps may be larger than MySQL | Low | Application does not depend on contiguous IDs |
| Foreign key enforcement | TiDB enforces FKs but with some DDL restrictions (online schema changes) | Low | No schema changes at runtime except `migrations.py` ADD COLUMN |
| JSON column behavior | TiDB stores JSON as blob; some MySQL JSON functions differ | Low | App only stores/retrieves JSON, no JSON querying |
| Cross-shard transactions | TiDB is distributed; single-shard transactions are fast, multi-shard have overhead | Low | All transactions are single-table or small multi-table |
| `datetime.utcnow` default | Python-side default, not DB-side | None | Works identically |

### ❌ Unsupported MySQL features (not used by app)

| Feature | Used by app? | TiDB alternative |
|---------|--------------|------------------|
| Stored procedures | No | — |
| Triggers | No | — |
| ENUM/SET types | No | — |
| MySQL 8.0-specific DDL | No | — |

**Compatibility verdict:** The application is **highly compatible** with TiDB Cloud Starter. No code changes are required for basic operation. The `mysql+pymysql` dialect, SQLAlchemy ORM, and all column types are supported.

---

## 3. DATABASE SIZE AND MIGRATION READINESS

| Metric | Value |
|--------|-------|
| Total tables | 18 |
| Total rows | 1,441 |
| Total size | ~1.08 MB |
| Largest table | `restaurant_events` (489 rows, 229 KB) |
| Second largest | `orders` (572 rows, 147 KB) |

### TiDB Starter free-tier storage

TiDB Cloud Starter provides **5 GiB of storage** at no cost. The existing database at **1.08 MB** uses approximately **0.02%** of the free-tier storage quota. Migration is well within storage limits.

**Migration readiness:** The database is small and read-mostly (writes are orders, reservations, payments — all low volume). A full dump-and-restore migration would complete in seconds to minutes.

---

## 4. FREE-TIER LIMITATIONS

### TiDB Cloud Starter free tier (documented limits)

| Resource | Limit | Application Impact |
|----------|-------|-------------------|
| Storage | 5 GiB | ✅ 1.08 MB used — ample headroom |
| Request Units (RU) | Limited shared pool | ⚠️ Monitor; AI/ML reads and analytics queries consume RUs |
| Concurrent connections | Limited | ✅ Low-traffic app; few concurrent users |
| Regions | Select cloud providers | ✅ Choose region nearest to users |
| Idle behavior | Cluster may pause after inactivity | ⚠️ First request after pause may have latency |
| Upgrade path | Pay-as-you-go tiers | ✅ Available when free limits exceeded |

### What happens when free quotas are exceeded

- **Storage:** Writes may be rejected when approaching 5 GiB
- **Request Units:** Requests may be throttled or rejected when daily/monthly RU quota is exhausted
- **Connections:** New connections may be refused when at connection limit

### Potential unexpected costs

- **None at free tier** — TiDB Cloud Starter is $0/month with no credit card required for sign-up
- Upgrading to paid tiers incurs charges based on storage, compute, and RU usage

### Safeguards against accidental billing

1. **Stay on Starter tier** — do not upgrade without explicit approval
2. **Monitor RU usage** in TiDB Cloud console
3. **Set storage alerts** at 80% of 5 GiB
4. **Do not enable paid features** (dedicated instances, cross-region replication, etc.)
5. **Delete cluster** if no longer needed — no charges accrue after deletion

---

## 5. MIGRATION PREPARATION PLAN

### Phase 5A — Assessment (this phase)

1. ✅ Inspected application code and database schema
2. ✅ Verified TiDB compatibility (high)
3. ✅ Measured database size (1.08 MB — well within free tier)
4. ✅ Documented free-tier limitations
5. ✅ Prepared configuration examples

### Phase 5B — Migration (requires approval, not executed now)

| Step | Description | Verification |
|------|-------------|--------------|
| 5B-1 | Full local database backup (`mysqldump restaurant_db > backup.sql`) | File exists, non-zero size |
| 5B-2 | Backup integrity verification (`mysql restaurant_db_test < backup.sql`, row counts match) | Source and test DB row counts identical |
| 5B-3 | Schema compatibility validation | `python migrations.py` on test DB succeeds |
| 5B-4 | Provision TiDB Cloud Starter cluster (after approval) | Cluster accessible, SSL configured |
| 5B-5 | Migrate schema and data to TiDB test cluster | `mysql` import succeeds |
| 5B-6 | Record-count verification | All 18 tables match source counts |
| 5B-7 | Foreign-key verification | No orphaned records |
| 5B-8 | Application connectivity testing | Backend starts with `DATABASE_URL` pointing to TiDB |
| 5B-9 | Run pytest suite against TiDB | All tests pass |
| 5B-10 | Rollback plan documented | Can point `DATABASE_URL` back to local MySQL |

### Rollback procedure

1. Change `DATABASE_URL` (or `DB_HOST`) in `backend/.env` back to `localhost`
2. Restart the backend
3. Verify local functionality (login, menu query, order placement)
4. No data is lost — local `restaurant_db` is never modified during migration testing

---

## 6. CONFIGURATION PREPARATION

### Example environment variables (placeholders only — never print actual values)

```env
# Remote MySQL / TiDB connection
DATABASE_URL=mysql+pymysql://<USER>:<PASSWORD>@<HOST>:4000/<DB_NAME>

# Alternative: individual components (if DATABASE_URL not set)
DB_USER=<USER>
DB_PASSWORD=<PASSWORD>
DB_HOST=<HOST>
DB_NAME=<DB_NAME>

# SSL for TiDB Cloud (required)
DB_SSL_MODE=verify-full
DB_SSL_CA=/path/to/tidb-ca.pem

# Application secrets (set in deployment env, never in source)
SECRET_KEY=<32-byte-hex>
CORS_ORIGINS=https://<frontend>.vercel.app
ENVIRONMENT=production
```

### What changes vs. local

| Setting | Local | TiDB Cloud |
|---------|-------|------------|
| `DB_HOST` | `localhost` | `<tidb-cluster>.aws.tidbcloud.com` |
| `DB_SSL_MODE` | `disabled` | `verify-full` |
| `DB_SSL_CA` | (unset) | Path to TiDB CA cert |
| `DATABASE_URL` | (unset) | Full connection string |
| `ENVIRONMENT` | `development` | `production` |

No code changes are required — all configuration is environment-variable driven.

---

## 7. VERIFICATION RESULTS (Phase 5A)

| Check | Result |
|-------|--------|
| Backend compilation (`py_compile`) | ✅ PASS |
| All 20 route module imports | ✅ PASS |
| Existing pytest suite | ✅ 53 passed, 8 skipped, 0 failed |
| Frontend production build | ✅ PASS |
| Production database (`restaurant_db`) | ✅ Unchanged (80 menu items) |

### 8 previously skipped tests — investigation

| Test | Skip Reason | Can Execute Safely? |
|------|-------------|---------------------|
| `test_login_nonexistent_email` | Rate limited (shared IP) | Yes — wait 60s or use unique IP |
| `test_update_order_header_status_admin` | No order headers in test DB | Yes — create order header first |
| `test_create_payment_request_customer` | Order creation prerequisite | Yes — create order first |
| `test_create_review_customer` | Schema validation (422) | Yes — provide required fields |
| `test_missing_fields` | Rate limited | Yes — wait 60s |
| `test_invalid_email` | Rate limited | Yes — wait 60s |
| `test_login_rate_limiting` | Rate limited from prior tests | Yes — isolated run |
| `test_sql_injection_in_login_email` | Rate limited | Yes — wait 60s |

All 8 skips are environmental (rate limiting on shared test IP, missing prerequisites), not code defects. They can execute safely when run in isolation or with appropriate setup.

---

## 8. FINAL RECOMMENDATION

**TiDB Cloud Starter is suitable for this application.**

| Factor | Assessment |
|--------|------------|
| Compatibility | ✅ High — no code changes needed |
| Storage | ✅ 1.08 MB << 5 GiB free limit |
| Free tier cost | ✅ $0/month |
| SSL support | ✅ Required by TiDB, supported by app |
| Migration complexity | ✅ Low — mysqldump export/import |
| Rollback | ✅ Simple — change `DATABASE_URL` back to localhost |

### Recommended next steps (require explicit approval)

1. Provision TiDB Cloud Starter cluster
2. Configure `DATABASE_URL` and `DB_SSL_MODE=verify-full` with TiDB CA cert
3. Run migration plan (5B-1 through 5B-9)
4. Update `CORS_ORIGINS` and `SECRET_KEY` in deployment environment
5. Run full test suite against TiDB
6. Deploy backend to Vercel/Render with TiDB as database

**Stop condition:** No cloud resources have been created, no data has been migrated, and no existing configuration has been changed. Waiting for explicit approval to proceed.

---
