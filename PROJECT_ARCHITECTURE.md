# PROJECT ARCHITECTURE — Paradise Restaurant Management System

**Audit Date:** 2026-11-05  
**Workspace:** `C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main`

---

## 1. HIGH-LEVEL ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT (Browser)                         │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  Customer       │  │  Admin          │  │  Public         │ │
│  │  Portal         │  │  Dashboard      │  │  Landing        │ │
│  │  (React 19)     │  │  (React 19)     │  │  (React 19)     │ │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘ │
└───────────│─────────────────────│─────────────────────│──────────┘
            │                     │                     │
            │     HTTPS / REST API (JSON)              │
            ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND                            │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    API ROUTER (20 modules)                  ││
│  │  auth │ menu │ orders │ reservations │ customers │ inventory││
│  │  kitchen │ analytics │ ai │ payments │ reviews │ settings  ││
│  └─────────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    MIDDLEWARE LAYER                         ││
│  │  JWT Auth │ CORS │ Request Logging │ Error Handling         ││
│  └─────────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    SERVICE LAYER                            ││
│  │  OrderService │ PaymentProvider │ RecommendationService   ││
│  │  RazorpayProvider │ ImageUpload │ NotificationService     ││
│  └─────────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    ML / AI MODULES                          ││
│  │  Recommender (TF-IDF) │ Sentiment (Naive Bayes)            ││
│  │  Forecasting (LinearReg) │ Pricing │ Waste Analytics       ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────┬───────────────────────────────────┘
                              │ SQLAlchemy ORM
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MYSQL 8 DATABASE                             │
│  15 Tables: menu, orders, order_headers, users, customers,     │
│  reservations, inventory, reviews, waste, payments,            │
│  restaurant_tables, restaurant_events, settings, staff,        │
│  suppliers, kitchen                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. COMMUNICATION FLOW

### Frontend → Backend
- **Protocol:** HTTPS REST API (JSON)
- **Base URL:** `VITE_API_URL` (dev: `http://127.0.0.1:8000`)
- **Authentication:** Bearer JWT in `Authorization` header
- **API Client:** `frontend/src/API.js` (Axios instance with interceptors)
- **Request/Response:** All endpoints return `{ data: ..., error: null }` or `{ data: null, error: ... }`

### Backend → Database
- **ORM:** SQLAlchemy 2.0 with declarative models
- **Connection:** `mysql+pymysql://` with connection pooling (`pool_pre_ping`, `pool_recycle=300`)
- **Session Management:** `get_db()` dependency yields `SessionLocal` per request
- **Migrations:** Manual via `migrations.py` helper (no Alembic)

### Backend → AI/ML
- **Integration:** Direct function calls from route handlers to `ml/` modules
- **Data Source:** Real-time queries from database via SQLAlchemy sessions
- **Training:** In-memory only (no persistent model serialization)
- **Caching:** Sentiment model cached in memory after first load

### Payment Flow
```
Customer Portal → createPaymentRequest() → PaymentProvider (dev/Razorpay)
                                              ↓
                                    QR Code / UPI Deep Link
                                              ↓
                                    Customer scans/pays
                                              ↓
                                    verifyPayment() → PaymentProvider
                                              ↓
                                    Webhook (Razorpay) / Dev simulation
                                              ↓
                                    OrderHeader.payment_status = "paid"
```

---

## 3. TECHNOLOGY STACK

| Layer | Technology | Version | Notes |
|-------|------------|---------|-------|
| **Frontend Framework** | React | 19 | Functional components, hooks |
| **Build Tool** | Vite | 8.2.2 | rolldown disabled |
| **HTTP Client** | Axios | Latest | Interceptors for auth |
| **QR Code** | qrcode.react | Latest | SVG generation |
| **CSS** | Plain CSS | — | 4 main files + component styles |
| **Backend Framework** | FastAPI | Latest | Automatic OpenAPI docs |
| **ASGI Server** | Uvicorn | Implied | Not explicitly in requirements |
| **Database** | MySQL | 8 | Via PyMySQL |
| **ORM** | SQLAlchemy | 2.0 | Declarative, no Alembic |
| **Validation** | Pydantic | v2 | Schemas for all endpoints |
| **Auth** | JWT + bcrypt | HS256, 1440min expiry | SECRET_KEY from env |
| **ML Libraries** | scikit-learn, pandas, numpy | Latest | TF-IDF, NB, LinearReg |
| **Payment** | Razorpay SDK | Optional | Dev provider default |
| **Image Processing** | Pillow | Latest | WebP conversion |

---

## 4. FRONTEND ARCHITECTURE

### Entry Points
- `main.jsx` → `App.jsx` → Routes via `react-router-dom` (implied)
- Lazy-loaded admin pages via `React.lazy()` + `Suspense`
- Single `AppShell` layout for authenticated views

### Key Components
| Component | Lines | Purpose |
|-----------|-------|---------|
| `CustomerPortal.jsx` | 4103 | Full customer experience (menu, cart, checkout, orders, reservations, bills, tracking, reviews, loyalty) |
| `Menu.jsx` | 1023 | Admin menu CRUD with image upload, bulk ops, category filters |
| `Orders.jsx` | 1339 | Admin orders + PaymentsAndBills component (payment history, QR, verification) |
| `Auth.jsx` | 7132 | Login/register with JWT storage |
| `Landing.jsx` | 654 | Public marketing page |
| `AppShell.jsx` | 15512 | Layout shell with navigation |

### State Management
- **Local State:** `useState`/`useReducer` per component
- **Persisted:** `localStorage` for favourites, auth token
- **Server State:** Fetched on mount via `useEffect` + API calls
- **No Global Store:** No Redux/Zustand — props drilling + context where needed

### API Integration (`frontend/src/API.js`)
- Axios instance with base URL from `VITE_API_URL`
- Request interceptor: attaches JWT from `localStorage`
- Response interceptor: normalizes `{ data, error }` envelope
- 40+ typed API functions (getMenu, createOrder, verifyPayment, etc.)

---

## 5. BACKEND ARCHITECTURE

### Route Modules (20 files)
```
routes/
├── auth.py              # JWT login/register/me (268 lines)
├── menu.py              # Menu CRUD + image upload (563 lines)
├── orders.py            # Orders + checkout + kitchen (43414 lines)
├── reservation.py       # Table reservations (13205 lines)
├── customers.py         # Customer CRM (2892 lines)
├── inventory.py         # Stock management (5586 lines)
├── kitchen.py           # Kitchen display system (3466 lines)
├── analytics.py         # Business analytics (11945 lines)
├── ai.py                # ML endpoints (13454 lines)
├── payments.py          # Payment requests/verification (38596 lines)
├── reviews.py           # Reviews + sentiment (3779 lines)
├── settings.py          # Restaurant settings (3339 lines)
├── dashboard.py         # Admin dashboard (5455 lines)
├── users.py             # User management (758 lines)
├── suppliers.py         # Supplier CRUD (1881 lines)
├── staff.py             # Staff management (1754 lines)
├── waste.py             # Waste tracking (8926 lines)
├── tables.py            # Restaurant tables + QR (9817 lines)
├── customer_bill.py     # Customer-facing bills (11819 lines)
└── suppliers.py         # (duplicate entry)
```

### Service Layer
| Service | File | Purpose |
|---------|------|---------|
| `PaymentProvider` | `services/payment_provider.py` | Abstract base + development provider |
| `RazorpayProvider` | `services/razorpay_provider.py` | Real Razorpay integration |
| `OrderService` | `services/order_service.py` | Order lifecycle, pricing, quotes |
| `RecommendationService` | `services/recommendation_service.py` | ML recommendation orchestration |

### Middleware
| Middleware | File | Purpose |
|------------|------|---------|
| `AuthMiddleware` | `middleware/auth.py` | JWT decode, user injection, role checks |

### ML Modules (5 modules)
| Module | Algorithm | Input | Output |
|--------|-----------|-------|--------|
| `recommender.py` | TF-IDF + Cosine Similarity | Customer order history + Menu | Ranked dish recommendations |
| `sentiment.py` | Multinomial Naive Bayes | Review text | Positive/Negative/Neutral + confidence |
| `forecasting.py` | Linear Regression | Daily order time series | 7-day demand/revenue forecast |
| `pricing.py` | Heuristic + ML | Menu, orders, inventory | Dynamic price suggestions |
| `waste.py` | Statistical | Waste records, orders | Waste trends, cost analysis |

---

## 6. DATABASE SCHEMA (15 Tables)

### Core Tables
| Table | Rows | Purpose |
|-------|------|---------|
| `menu` | 80 | Dishes with price, category, image, availability |
| `orders` | 572 | Individual dish lines (legacy + new order_id) |
| `order_headers` | ~200 | Checkout-level orders with totals, status, payment |
| `users` | 6 | Authentication accounts (admin, customer) |
| `customers` | ~50 | CRM records (name, email, phone, loyalty) |
| `reservations` | ~30 | Table bookings with date/time/guests |
| `inventory` | ~40 | Stock items with cost, supplier, minimum |
| `reviews` | ~25 | Customer feedback with sentiment |
| `waste` | ~15 | Waste records for analytics |
| `payments` | ~100 | Payment attempt ledger (dev + Razorpay) |

### Supporting Tables
| Table | Purpose |
|-------|---------|
| `restaurant_tables` | Physical tables with QR tokens |
| `restaurant_events` | Operational event log (audit trail) |
| `settings` | Restaurant config (name, tax, currency, AI toggle) |
| `staff` | Employee records |
| `suppliers` | Vendor management |
| `kitchen` | Kitchen display system tickets |
| `menu_customizations` | Add-ons linked to inventory |

### Key Relationships
- `orders.order_id` → `order_headers.id` (many-to-one, nullable for legacy)
- `orders.user_id` → `users.id` (ownership)
- `reservations.user_id` → `users.id`
- `payments.order_id` → `order_headers.id` (RESTRICT delete)
- `menu_customizations.menu_id` → `menu.id` (CASCADE)
- `menu_customizations.inventory_id` → `inventory.id` (RESTRICT)

---

## 7. DEPLOYMENT ARCHITECTURE (PLANNED)

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   Render.com     │     │   Render.com     │     │  External MySQL  │
│  Frontend Static │     │  Backend Web     │     │  (Aiven/         │
│  Site (Vite)     │◄────│  Service (FastAPI)│────►│  PlanetScale/    │
│                  │     │                  │     │  Self-managed)   │
└──────────────────┘     └──────────────────┘     └──────────────────┘
         │                       │                       │
         │              ┌────────┴────────┐              │
         │              │  Environment    │              │
         └─────────────►│  Variables      │◄─────────────┘
                        │  (SECRET_KEY,   │
                        │   DB_URL,       │
                        │   RAZORPAY_*)   │
                        └─────────────────┘
```

**Missing:** `render.yaml` (not created), production MySQL strategy (not documented)

---

## 8. SECURITY ARCHITECTURE

| Layer | Implementation |
|-------|----------------|
| **Transport** | HTTPS enforced in production (CORS_ORIGINS) |
| **Authentication** | JWT (HS256) with 24hr expiry, SECRET_KEY from env |
| **Authorization** | Role-based: `admin` vs `customer` middleware |
| **Passwords** | bcrypt (passlib) with default rounds |
| **SQL Injection** | SQLAlchemy ORM parameterization |
| **Secrets** | All in `.env`, never in code or frontend |
| **Payments** | Fail-closed: invalid config = disabled payments |
| **Webhooks** | Idempotent via `provider_reference` UNIQUE constraint |

---

## 9. DATA FLOW SUMMARY

| Flow | Path | Key Files |
|------|------|-----------|
| **Customer Menu Browse** | CustomerPortal → `getMenu()` → `menu` table → JSON | `API.js`, `menu.py`, `CustomerPortal.jsx` |
| **Place Order** | Cart → `checkoutCart()` → `create_order` → `orders` + `order_headers` | `API.js`, `orders.py`, `order_service.py` |
| **Payment** | Order → `createPaymentRequest()` → Provider → QR → `verifyPayment()` | `payments.py`, `payment_provider.py` |
| **Recommendations** | Profile → `getMyRecommendations()` → TF-IDF → ranked dishes | `ai.py`, `recommender.py`, `recommendation_service.py` |
| **Sentiment** | Review submit → `createReview()` → Naive Bayes → sentiment stored | `reviews.py`, `sentiment.py` |
| **Forecasting** | Admin → `getDemandForecast()` → LinearReg → 7-day prediction | `ai.py`, `forecasting.py` |