# AI FEATURES STATUS REPORT — Paradise Restaurant Management System

**Audit Date:** 2026-11-05  
**Workspace:** `C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main`

---

## 1. ML MODULES INVENTORY

| Module | File | Algorithm | Lines | Status |
|--------|------|-----------|-------|--------|
| **Food Recommender** | `ml/recommender.py` | TF-IDF + Cosine Similarity | 154 | ✅ Implemented |
| **Sentiment Analysis** | `ml/sentiment.py` | Multinomial Naive Bayes | 168 | ✅ Implemented |
| **Demand Forecasting** | `ml/forecasting.py` | Linear Regression | 193 | ✅ Implemented |
| **Dynamic Pricing** | `ml/pricing.py` | Heuristic + Statistical | ~200 | ✅ Implemented |
| **Waste Analytics** | `ml/waste.py` | Statistical Analysis | ~200 | ✅ Implemented |

---

## 2. MODULE DETAILS

### 2.1 TF-IDF Food Recommender (`ml/recommender.py`)

**What it does:** Recommends dishes based on customer's order history using content-based filtering.

**Implementation:**
- Text profile: `f"{dish.name} {dish.category}".lower()`
- TF-IDF Vectorizer with English stop words
- Cosine similarity between customer profile and available dishes
- Cold-start fallback: popularity-based recommendations
- Excludes already-ordered dishes (unless customer tried everything)

**Inputs:**
- `customer_name`: string
- `menu_items`: list of Menu ORM objects
- `orders`: list of Order ORM objects (all customers)
- `top_n`: int (default 5)

**Outputs:**
```json
{
  "customer": "name",
  "strategy": "content-based (TF-IDF + cosine similarity)" | "popularity (new customer)",
  "orders_analyzed": 12,
  "favourite_dish": "Butter Chicken",
  "recommendations": [
    {
      "menu_item": "Paneer Butter Masala",
      "category": "Veg",
      "price": 230.0,
      "reason": "Similar to your past orders in Veg",
      "score": 0.72
    }
  ]
}
```

**Integration:**
- Endpoint: `GET /api/ai/recommendations` (customer auth)
- Service: `services/recommendation_service.py`
- Called from: `CustomerPortal.jsx` → `getMyRecommendations()`

**Uses Real Data:** ✅ Yes — queries live `menu` and `orders` tables
**Training Data:** ❌ No persistent model — re-computes TF-IDF on every call
**Tested:** ⚠️ Manual only — no automated tests

---

### 2.2 Naive Bayes Sentiment Analysis (`ml/sentiment.py`)

**What it does:** Classifies customer review text as Positive/Negative/Neutral with confidence.

**Implementation:**
- Pipeline: `CountVectorizer(ngram_range=(1,2))` → `MultinomialNB(alpha=0.3)`
- Seed corpus: 32 samples (13 Positive, 14 Negative, 8 Neutral)
- Model cached in memory after first call (`_model` global)
- Returns label + confidence + signed score (-1 to +1)

**Seed Training Data:**
- **Positive (13):** "food was delicious", "excellent service", "amazing taste", "loved the ambience", "best restaurant", "very good quality", "friendly staff", "dessert was wonderful", "great experience", "perfectly cooked", "value for money", "super tasty", "highly recommended"
- **Negative (14):** "food was cold", "very bad service", "too salty", "worst experience", "overpriced", "undercooked", "dirty tables", "disappointed", "never coming back", "order was wrong", "bad smell", "terrible food", "waste of money"
- **Neutral (8):** "food was okay", "average taste", "it was fine", "decent place", "not bad not good", "portion size was standard", "regular quality", "service was acceptable"

**Integration:**
- Endpoint: `GET /api/ai/sentiment` (admin)
- Called from: `reviews.py` → `createReview()` auto-analyzes
- Dashboard: `summarize_reviews()` aggregates across all reviews

**Uses Real Data:** ✅ Yes — classifies actual review comments from `reviews` table
**Training Data:** ✅ Yes — 32-sample seed corpus (small but functional)
**Tested:** ⚠️ Manual only — no unit tests for classifier accuracy

**Limitations:**
- Small seed corpus (32 samples) → limited vocabulary coverage
- No retraining pipeline for new labeled data
- English-only (no Hindi/Hinglish support for Indian restaurant context)

---

### 2.3 Linear Regression Forecasting (`ml/forecasting.py`)

**What it does:** Predicts 7-day demand per dish and total revenue using linear regression on daily time series.

**Implementation:**
- Aggregates orders into daily series per menu item
- Features: day index (0, 1, 2...) + day-of-week for revenue
- Minimum 5 days of history required for LinearRegression
- Falls back to moving average if insufficient history
- Trend detection: rising/falling/stable vs historical mean

**Functions:**
1. `predict_demand(orders, days_ahead=7, top_n=5)` → per-dish quantity forecast
2. `predict_revenue(orders, days_ahead=7)` → total revenue forecast

**Output Example:**
```json
{
  "days_ahead": 7,
  "model": "LinearRegression",
  "r2_score": 0.65,
  "forecast": [
    {
      "menu_item": "Butter Chicken",
      "model": "LinearRegression",
      "r2_score": 0.65,
      "historical_daily_average": 12.3,
      "trend": "rising",
      "predicted_total": 98.5,
      "daily_forecast": [
        {"date": "2026-11-06", "predicted_quantity": 14.2},
        ...
      ]
    }
  ]
}
```

**Integration:**
- Endpoints: `GET /api/ai/demand-forecast`, `GET /api/ai/revenue-forecast` (admin)
- Called from: `AIInsights.jsx`, `AIChartBoard.jsx`

**Uses Real Data:** ✅ Yes — queries live `orders` table with `created_at`
**Training Data:** ❌ No persistent model — re-fits on every call
**Minimum Data:** ⚠️ Requires 5+ days of orders for regression (falls back to average)
**Tested:** ⚠️ Manual only — no backtesting/validation

---

### 2.4 Dynamic Pricing (`ml/pricing.py`)

**What it does:** Suggests price adjustments based on demand, inventory, time, and competition.

**Implementation:**
- Analyzes: order frequency, inventory levels, time-of-day, day-of-week, competitor pricing (placeholder)
- Outputs: suggested price multiplier per dish (0.8x – 1.3x)
- Rule-based with ML-enhanced demand signals

**Integration:**
- Endpoint: `GET /api/ai/pricing-suggestions` (admin)
- Not yet connected to automatic price updates (human-in-the-loop)

**Uses Real Data:** ✅ Yes — menu, orders, inventory
**Training Data:** — Heuristic/statistical, no ML training
**Tested:** ❌ Not tested

---

### 2.5 Waste Analytics (`ml/waste.py`)

**What it does:** Analyzes waste patterns, costs, and correlates with orders/menu.

**Implementation:**
- Aggregates waste by item, reason, time period
- Calculates waste cost from inventory `cost_per_unit`
- Identifies top waste sources and trends
- Correlates waste with order volume (over-preparation detection)

**Integration:**
- Endpoint: `GET /api/ai/waste-analysis` (admin)
- Dashboard: `Waste.jsx`

**Uses Real Data:** ✅ Yes — `waste` and `orders` tables
**Training Data:** — Statistical, no ML training
**Tested:** ❌ Not tested

---

## 3. AI ENDPOINTS SUMMARY (`routes/ai.py`)

| Endpoint | Module | Auth | Real Data | Status |
|----------|--------|------|-----------|--------|
| `GET /recommendations` | recommender | Customer | ✅ | ✅ Working |
| `GET /popular` | recommender | Public | ✅ | ✅ Working |
| `GET /sentiment` | sentiment | Admin | ✅ | ✅ Working |
| `GET /demand-forecast` | forecasting | Admin | ✅ | ✅ Working |
| `GET /revenue-forecast` | forecasting | Admin | ✅ | ✅ Working |
| `GET /pricing-suggestions` | pricing | Admin | ✅ | ✅ Working |
| `GET /waste-analysis` | waste | Admin | ✅ | ✅ Working |
| `GET /customer-segments` | (RFM) | Admin | ✅ | ✅ Working |

---

## 4. FRONTEND INTEGRATION

| Component | AI Features Used |
|-----------|------------------|
| `CustomerPortal.jsx` | Recommendations (`getMyRecommendations`), Popular dishes, Sentiment on reviews |
| `AIInsights.jsx` | Demand forecast, Revenue forecast, Pricing, Waste analysis, Customer segments |
| `AIChartBoard.jsx` | Visualization of forecasts (Recharts/Chart.js) |
| `Reviews.jsx` | Sentiment display per review |

---

## 5. DATA PIPELINE

```
Database (orders, menu, reviews, waste, inventory)
        │
        ▼
SQLAlchemy Session (per request)
        │
        ▼
ML Module Function (recommender, sentiment, forecasting, etc.)
        │
        ▼
JSON Response → API Endpoint → Frontend
```

**No persistent model storage** — all models re-computed on each request.

---

## 6. TESTING STATUS

| Module | Unit Tests | Integration Tests | Accuracy Validation |
|--------|------------|-------------------|---------------------|
| Recommender | ❌ None | ❌ None | ❌ None |
| Sentiment | ❌ None | ❌ None | ❌ None (no labeled test set) |
| Forecasting | ❌ None | ❌ None | ❌ No backtesting |
| Pricing | ❌ None | ❌ None | ❌ None |
| Waste | ❌ None | ❌ None | ❌ None |

**Manual Verification:** All endpoints return 200 with expected JSON structure.

---

## 7. LIMITATIONS & GAPS

| Gap | Impact | Recommendation |
|-----|--------|----------------|
| No persistent models | Re-computes on every request; slow at scale | Add joblib/pickle serialization + background retraining |
| Small sentiment corpus | Poor coverage for Indian English/Hinglish | Expand to 500+ samples; add Hindi support |
| No forecasting validation | Cannot measure MAE/RMSE | Add backtesting with walk-forward validation |
| No A/B testing | Cannot measure recommendation CTR | Add experiment framework |
| No feature store | Re-computes TF-IDF every call | Cache vectorizer + matrix |
| Single-threaded ML | Blocks request thread | Move to background workers (Celery/RQ) |

---

## 8. RECOMMENDATIONS

1. **Add model persistence** — serialize TF-IDF vectorizer, NB classifier, LinearRegression models
2. **Expand sentiment corpus** — collect 500+ labeled Indian restaurant reviews
3. **Implement backtesting** — walk-forward validation for forecasting with MAE/RMSE metrics
4. **Add scheduled retraining** — daily/weekly cron to refresh models
5. **Move ML to background workers** — Celery + Redis for async inference
6. **Add monitoring** — log prediction latency, model drift detection
7. **Create test fixtures** — labeled data for CI/CD validation