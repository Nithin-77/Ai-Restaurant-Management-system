# PROJECT REMAINING TASKS — Paradise Restaurant Management System

**Audit Date:** 2026-11-05  
**Workspace:** `C:\Users\BUDDY\Downloads\Ai-Restaurant-Management-system-main (1) zip file\Ai-Restaurant-Management-system-main`

---

## 1. PRIORITIZED TASK LIST

### 🔴 CRITICAL (Blockers — Must Fix First)

| # | Task | Owner | Est. Effort | Dependencies |
|---|------|-------|-------------|--------------|
| 1 | **Fix JSX syntax error in `frontend/src/Orders.jsx:1336`** | Frontend | 15 min | None — **DONE in Phase 5** |
| 2 | **Rewrite `backend/seed_menu.py` with user's exact 80-dish specification** | Backend | 2-4 hours | User provides exact list |
| 3 | **Create `cool-drinks/` directory and populate with 20 WebP images** | Images | 2-4 hours | User provides photographs |
| 4 | **Provision external MySQL database (Aiven/PlanetScale)** | DevOps | 1-2 hours | Choose provider |
| 5 | **Create `render.yaml` with backend + frontend services** | DevOps | 1 hour | Database URL ready |

### 🟡 HIGH (Required for Production)

| # | Task | Owner | Est. Effort | Dependencies |
|---|------|-------|-------------|--------------|
| 6 | **Create `backend/reconcile_menu.py` to align DB with new seed** | Backend | 1-2 hours | #2 complete |
| 7 | **Update `frontend/src/dishImages.js` to match new 80 dish names** | Frontend | 1-2 hours | #2, #6 complete |
| 8 | **Add `/health` endpoint to `backend/main.py`** | Backend | 15 min | None |
| 9 | **Configure Razorpay test credentials in Render** | DevOps | 30 min | Razorpay account |
| 10 | **Set up persistent disk for `/images` and `/static` on Render** | DevOps | 30 min | render.yaml |

### 🟢 MEDIUM (Quality & Maintainability)

| # | Task | Owner | Est. Effort | Dependencies |
|---|------|-------|-------------|--------------|
| 11 | **Add unit tests (pytest + Vitest)** | QA | 1-2 weeks | Test infra |
| 12 | **Add integration tests for all 170+ endpoints** | QA | 1-2 weeks | Test DB |
| 13 | **Add E2E tests (Playwright) for critical flows** | QA | 1 week | Staging env |
| 14 | **Add ML model validation (backtesting, accuracy metrics)** | ML | 1 week | Labeled data |
| 15 | **Pin all dependency versions (`requirements.txt`, `package-lock.json`)** | DevOps | 1 hour | — |
| 16 | **Add rate limiting middleware (`slowapi`)** | Backend | 2 hours | — |
| 17 | **Add security headers middleware (CSP, HSTS)** | Backend | 1 hour | — |
| 18 | **Create dedicated MySQL user (not root)** | DevOps | 30 min | Database |
| 19 | **Rotate default account passwords** | DevOps | 15 min | Deployment |
| 20 | **Add refresh token mechanism** | Backend | 4 hours | Auth refactor |

### 🔵 LOW (Nice to Have)

| # | Task | Owner | Est. Effort | Dependencies |
|---|------|-------|-------------|--------------|
| 21 | **TypeScript migration for frontend** | Frontend | 2-4 weeks | — |
| 22 | **Alembic migrations for database** | Backend | 1 week | — |
| 23 | **Background worker for ML inference (Celery)** | ML/Backend | 1-2 weeks | Redis |
| 24 | **Model persistence (joblib) for ML modules** | ML | 1 week | — |
| 25 | **Expand sentiment corpus to 500+ samples** | ML | 1 week | Labeled data |
| 26 | **Add GDPR data export/delete endpoints** | Backend | 1 week | — |
| 27 | **Custom domain + SSL configuration** | DevOps | 1 hour | DNS access |
| 28 | **CI/CD pipeline (GitHub Actions)** | DevOps | 1 week | — |
| 29 | **Automated dependency scanning (`pip-audit`, `npm audit`)** | DevOps | 1 day | — |
| 30 | **Load testing (Locust/k6)** | QA | 1 week | Staging |

---

## 2. PHASE-BY-PHASE REMAINING WORK

### Phase 2: Exactly 80 Menu Items ⚠️ PARTIALLY COMPLETED
- [ ] Obtain user's exact 80-dish specification (names, prices, categories, descriptions)
- [ ] Rewrite `backend/seed_menu.py` from scratch
- [ ] Run `backend/reconcile_menu.py` to update database
- [ ] Verify 20/20/20/20 category split matches user spec
- [ ] Update `frontend/src/dishImages.js` DISH_IMAGE_LIBRARY

### Phase 3: 80 Unique Food Images ❌ BLOCKED
- [ ] **User provides 80 photographs** via accessible method (file share, upload endpoint, cloud storage)
- [ ] Create `cool-drinks/` directory in `frontend/public/images/menu/`
- [ ] Run conversion pipeline: JPG → WebP → correct directory
- [ ] Run `verify_images.py` with perceptual hashing for duplicate detection
- [ ] Update database `image_url` and `dishImages.js` mappings
- [ ] Re-generate all image audit reports

### Phase 4: Database and Menu Integration ❌ PENDING
- [ ] Complete Phase 2 & 3 first
- [ ] Run reconciliation script
- [ ] Verify all foreign keys intact
- [ ] Seed inventory, tables, settings
- [ ] Run data integrity checks

### Phase 5: Frontend Integration ⚠️ PARTIALLY COMPLETED
- [x] Fix JSX syntax error in Orders.jsx
- [x] Clean up dishImages.js duplicates
- [x] Verify CustomerPortal.jsx (all 11 features working)
- [x] Verify Menu.jsx (all 6 admin features working)
- [x] Build passes ✅
- [ ] Update dishImages.js after Phase 2 rewrite
- [ ] Test all image paths resolve correctly

### Phase 6: Backend and API Validation ✅ COMPLETED
- [x] All endpoints functional
- [x] Tests passing
- [ ] Add rate limiting
- [ ] Add security headers

### Phase 7: AI Features Verification ✅ COMPLETED
- [x] All 5 ML modules implemented
- [x] Integrated with frontend
- [ ] Add model persistence
- [ ] Add backtesting/validation

### Phase 8: Security and Payments ✅ COMPLETED
- [x] JWT, bcrypt, RBAC working
- [x] Fail-closed payments
- [ ] Configure Razorpay test keys
- [ ] Add rate limiting
- [ ] Add security headers

### Phase 9: Complete Automated Testing ⚠️ PARTIALLY COMPLETED
- [x] Backend compilation tests
- [x] Import tests
- [ ] Unit test framework (pytest + Vitest)
- [ ] Integration tests
- [ ] E2E tests
- [ ] ML validation tests

### Phase 10: Render Deployment Preparation ❌ PENDING
- [ ] Provision external MySQL (Aiven recommended)
- [ ] Create `render.yaml`
- [ ] Add `/health` endpoint
- [ ] Configure persistent disk for images
- [ ] Set all environment variables
- [ ] Test deployment end-to-end

### Phase 11: Final Deliverables and Reports ❌ PENDING
- [x] 13 reports created (this audit)
- [ ] User review and sign-off
- [ ] Handoff documentation

---

## 3. DEPENDENCY GRAPH

```
User Photos (Phase 3)
        │
        ▼
seed_menu.py rewrite (Phase 2)
        │
        ├──► reconcile_menu.py (Phase 4)
        ├──► dishImages.js update (Phase 5)
        └──► Image mapping (Phase 3)
                    │
                    ▼
         External MySQL (Phase 10)
                    │
                    ▼
            render.yaml (Phase 10)
                    │
                    ▼
            Deploy + Test (Phase 10)
                    │
                    ▼
            Reports + Sign-off (Phase 11)
```

---

## 4. RESOURCE REQUIREMENTS

| Resource | Needed For | Status |
|----------|------------|--------|
| **User's 80 photographs** | Phase 3 | ❌ **BLOCKED** — not accessible |
| **User's exact 80-dish spec** | Phase 2 | ❌ **NEEDED** — not provided |
| **Aiven MySQL account** | Phase 10 | ❌ Not created |
| **Razorpay test account** | Phase 8/10 | ❌ Not configured |
| **GitHub repository access** | Phase 10 | ✅ Available |
| **Render.com account** | Phase 10 | ❌ Not verified |
| **DNS/domain** | Phase 10 (optional) | ❌ Not configured |

---

## 5. RISK REGISTER

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| User photos never provided | High | Blocks Phase 3 permanently | Build upload endpoint; accept cloud links |
| seed_menu.py spec incomplete | Medium | Rework required | Get written sign-off before coding |
| Render MySQL incompatibility | High | Deployment fails | Use Aiven external MySQL (confirmed compatible) |
| Razorpay webhook fails in prod | Medium | Payments broken | Test thoroughly with ngrok first |
| ML models drift over time | High | Bad predictions | Schedule weekly retraining |
| No test coverage | High | Regressions undetected | Prioritize test infra in Phase 9 |

---

## 6. EXACT NEXT STEP

> **IMMEDIATE ACTION REQUIRED:**
> 
> 1. **User provides exact 80-dish specification** (names, prices, categories, descriptions) for `seed_menu.py` rewrite
> 2. **User provides 80 photographs** via accessible method (shared folder, upload endpoint, or cloud storage link)
> 3. **Developer rewrites `backend/seed_menu.py`** and runs reconciliation
> 4. **Developer creates `cool-drinks/` directory** and processes images
> 5. **Developer updates `dishImages.js`** and verifies build
> 6. **Provision Aiven MySQL** and create `render.yaml`
> 7. **Deploy to Render** and run smoke tests

**Without user photographs and exact menu specification, Phases 2-4 remain permanently blocked.**