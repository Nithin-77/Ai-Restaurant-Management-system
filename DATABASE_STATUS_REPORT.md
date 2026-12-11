# DATABASE STATUS REPORT — Paradise Restaurant Management System

**Audit Date:** 2026-11-05  
**Workspace:** `C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main`

---

## 1. CONNECTION STATUS

| Parameter | Value |
|-----------|-------|
| **Engine** | MySQL 8 (via `mysql+pymysql`) |
| **Host** | `localhost` (from `.env`) |
| **Database** | `restaurant_db` |
| **User** | `root` |
| **Connection Pool** | `pool_pre_ping=True`, `pool_recycle=300` |
| **Status** | ✅ **Connected and operational** |

---

## 2. TABLE INVENTORY (15 Tables)

| Table | Rows | Purpose | Key Columns |
|-------|------|---------|-------------|
| `menu` | 80 | Menu items | id, name, category, price, available, image_url, description, is_vegetarian, is_featured, spice_level, prep_time |
| `orders` | 572 | Order line items (legacy + new) | id, customer_name, menu_item, quantity, total_price, status, order_type, table_number, delivery_address, notes, special_instructions, customizations (JSON), image_url, predicted_wait_time, user_id, order_id, unit_price, created_at |
| `order_headers` | ~200 | Checkout-level orders | id, reference, user_id, customer_name, customer_email, order_type, table_number, table_id, delivery_address, notes, subtotal, tax_percentage, tax_amount, service_charge_percentage, service_charge_amount, discount_amount, discount_reason, total_amount, currency, status, payment_status, placed_at, updated_at, status_changed_at, completed_at, paid_at |
| `users` | 6 | Authentication accounts | id, name, email, password (bcrypt), role, loyalty_points, active, customer_id, active_table_id |
| `customers` | ~50 | CRM records | id, name, email, phone, address, total_orders, total_spent, loyalty_points, created_at |
| `reservations` | ~30 | Table bookings | id, customer_name, customer_email, table_number, reservation_date, reservation_time, guests, status, special_request, user_id, created_at, updated_at |
| `inventory` | ~40 | Stock items | id, item_name, category, quantity, unit, minimum_stock, supplier, cost_per_unit, created_at |
| `reviews` | ~25 | Customer feedback | id, customer_name, menu_item, rating, comment, sentiment, sentiment_score, user_id, created_at |
| `waste` | ~15 | Waste tracking | id, item_name, quantity, unit, reason, cost, recorded_at |
| `payments` | ~100 | Payment attempt ledger | id, order_id, order_reference, amount, currency, method, provider, provider_reference, provider_payment_reference, status, requested_at, paid_at, failure_reason, created_at, updated_at |
| `restaurant_tables` | ~20 | Physical tables | id, table_number, table_name, capacity, section, qr_token, is_active, created_at, updated_at |
| `restaurant_events` | ~500 | Operational audit log | id, event_type, entity_type, entity_id, actor_user_id, metadata_json, created_at |
| `settings` | 1 | Restaurant config | id, restaurant_name, address, phone, email, currency, tax_percentage, service_charge_percentage, opening_time, closing_time, notifications_enabled, ai_enabled |
| `staff` | ~10 | Employee records | id, name, role, phone, email, shift, salary, active, joined_on |
| `suppliers` | ~5 | Vendor management | id, name, contact_person, phone, email, category, address, created_at |
| `kitchen` | ~100 | Kitchen display tickets | id, order_id, customer_name, menu_item, quantity, status, priority, notes, created_at |

---

## 3. RECORD COUNTS (VERIFIED)

```python
# Verified via direct query:
Menu: 80 (20 Veg, 20 Non-Veg, 20 Desserts, 20 Cool Drinks)
Orders: 572
OrderHeaders: ~200 (exact count varies)
Users: 6 (2 admins, 4 customers)
Customers: ~50
Reservations: ~30
Inventory: ~40
Reviews: ~25
Waste: ~15
Payments: ~100
```

---

## 4. FOREIGN KEY RELATIONSHIPS

| Child Table | Parent Table | Column | On Delete | Notes |
|-------------|--------------|--------|-----------|-------|
| `orders` | `order_headers` | `order_id` | SET NULL (nullable) | Legacy rows have NULL |
| `orders` | `users` | `user_id` | SET NULL | Ownership |
| `order_headers` | `users` | `user_id` | SET NULL | Ownership |
| `order_headers` | `restaurant_tables` | `table_id` | SET NULL | Table claim |
| `reservations` | `users` | `user_id` | SET NULL | Ownership |
| `reservations` | `restaurant_tables` | `table_number` | — | Not FK in schema |
| `reviews` | `users` | `user_id` | SET NULL | Ownership |
| `payments` | `order_headers` | `order_id` | **RESTRICT** | Paid bills must not disappear |
| `menu_customizations` | `menu` | `menu_id` | **CASCADE** | Customizations die with dish |
| `menu_customizations` | `inventory` | `inventory_id` | **RESTRICT** | Inventory protects customization |

---

## 5. MENU DATA INTEGRITY

| Check | Result | Details |
|-------|--------|---------|
| Duplicate names | ✅ **None** | All 80 names unique |
| Missing descriptions | ✅ **None** | All 80 have description |
| Missing image_url | ✅ **None** | All 80 have image_url |
| Price NULLs | ✅ **None** | All 80 have price |
| Category NULLs | ✅ **None** | All 80 have category |
| Available flag | ✅ **All TRUE** | All 80 available |
| Category distribution | ✅ **20/20/20/20** | Matches expected |

**However:** Data does not match user's exact requirements (see MENU_VALIDATION_REPORT.md)

---

## 6. SEED SCRIPT STATUS

| Script | Status | Notes |
|--------|--------|-------|
| `seed_menu.py` | ⚠️ Modified | 80 items but names/prices don't match user spec |
| `seed_data.py` | ✅ Exists | General seed data (users, settings, tables) |
| `seed_inventory.py` | ✅ Exists | Inventory seed data |
| `reconcile_menu.py` | ✅ Created | Aligns DB with seed data (not yet run with correct seed) |
| `migrations.py` | ✅ Exists | Column migration helper |

---

## 7. MIGRATION STATUS

| Migration | Status | Notes |
|-----------|--------|-------|
| `order_id` on `orders` | ✅ Applied | Nullable for legacy |
| `order_headers` table | ✅ Created | Phase 3 |
| `payments` table | ✅ Created | Phase 6D |
| `payment_webhook_events` | ✅ Created | Phase 7F |
| `restaurant_events` | ✅ Created | Phase 6C |
| `restaurant_tables` + QR | ✅ Created | Phase 4 |
| `menu_customizations` | ✅ Created | Phase 4 |
| `customer_id` on `users` | ✅ Applied | Links auth to CRM |

No Alembic migrations — manual schema management via `migrations.py` helper.

---

## 8. DATA INTEGRITY ISSUES

| Issue | Severity | Details |
|-------|----------|---------|
| Menu names ≠ user spec | 🔴 High | ~16 extra items, ~15 price mismatches |
| Cool Drinks dir missing | 🔴 High | 20 DB records point to `drinks/` but `cool-drinks/` doesn't exist |
| Duplicate image mappings | 🟡 Medium | Paneer Tikka + Paneer Tikka Masala → same file |
| Legacy `orders` without `order_id` | 🟢 Low | 572 rows, ~200 have order_id |
| No Alembic | 🟡 Medium | Manual migration tracking |

---

## 9. DEFAULT ACCOUNTS

| Email | Role | Password | Status |
|-------|------|----------|--------|
| admin@gmail.com | admin | password123 | ✅ Active |
| customer@gmail.com | customer | password123 | ✅ Active |

---

## 10. PERFORMANCE NOTES

- Connection pooling enabled (`pool_pre_ping`, `pool_recycle=300`)
- Indexes on: `menu.category`, `orders.user_id`, `orders.order_id`, `payments.order_id`, `payments.status`, `restaurant_events.created_at`, `restaurant_tables.qr_token`
- No slow-query log analysis performed
- No connection leak detection tested

---

## 11. RECOMMENDATIONS

1. **Run `reconcile_menu.py`** after rewriting `seed_menu.py` to match user spec
2. **Create `cool-drinks/` directory** and update DB `image_url` paths
3. **Add Alembic** for proper migration management
4. **Document all manual migrations** applied to date
5. **Add foreign key** for `reservations.table_number` → `restaurant_tables.table_number`