# Deployment Guide: Render API + Vercel Frontend

The project is configured for a FastAPI backend on Render and a Vite/React
frontend on Vercel. Deployments use the existing `render.yaml` and the
frontend-specific `frontend/vercel.json`.

## 1. Deploy the backend to Render

1. Push the repository to GitHub and create a Render Blueprint from it.
   Render reads `render.yaml` from the repository root.
2. Provide these prompted values:
   - `DATABASE_URL`: the connection URI for a reachable PostgreSQL database.
   - `CUSTOMER_ENTRY_BASE_URL`: the same frontend URL, used for table QR links.
   `CORS_ORIGINS` is set in the Blueprint to the Vercel origin shown in the
   deployment screenshot. If your Vercel URL differs, set it to the exact
   origin (no trailing slash); multiple origins can be comma-separated.
3. Keep the generated `SECRET_KEY`, `DB_SSL_MODE=require`, and the demo
   payment settings supplied by the Blueprint.
4. Deploy and wait for the service health check at `/health` to pass. The
   backend initializes the schema during startup, so the database must be
   reachable before the service can become healthy.

The Render service uses `backend/requirements.txt` and starts with Uvicorn on
Render's assigned port. The backend runtime is Python 3.12.

## 2. Deploy the frontend to Vercel

1. Import the same GitHub repository as a Vercel project.
2. Set **Root Directory** to `frontend`. This makes Vercel use
   `frontend/vercel.json` for SPA route fallback.
3. Set the project environment variable `VITE_API_URL` to the deployed Render
   backend origin, for example `https://your-backend.onrender.com`.
   Set it for every environment you intend to use, then deploy or redeploy.
4. Confirm the Vercel site loads and that its API requests go to the Render
   domain. If the browser reports a CORS error, ensure Render's
   `CORS_ORIGINS` exactly matches the Vercel origin.

For Vercel Preview deployments that call the backend, add the Preview origin
to Render's comma-separated `CORS_ORIGINS` as well.

The production frontend build is `npm run build`; Vercel publishes `dist`.
Do not configure the Vercel project's root directory as the repository root
for this split deployment: the root `vercel.json` describes a separate
combined Vercel/serverless setup.

## 3. Demo behavior and limitations

- The Blueprint sets `PAYMENT_MODE=development` and
  `PAYMENT_PROVIDER=development`. Payments are simulated; no real payment
  provider is configured.
- The backend health endpoint confirms the app process is serving requests.
  Backend startup also connects to the configured database and initializes
  its tables.
- Bundled frontend images are part of the deployment. Files uploaded by the
  app to Render's local filesystem are ephemeral and can disappear after a
  restart or redeploy; persistent upload storage is needed if those uploads
  must survive.
- Vercel and Render service URLs are assigned by the platforms. Use the actual
  deployed URLs in `VITE_API_URL` and `CUSTOMER_ENTRY_BASE_URL`; make sure
  `CORS_ORIGINS` exactly matches the Vercel origin.

## Local validation

- `npm run build` in `frontend`: passed.
- Backend runtime module compilation: passed.
- `python -m pytest -q tests` in `backend`: 53 passed, 8 skipped.
- `npm run lint` currently reports existing lint and parsing errors. It is not
  run by the configured frontend production build, so it does not block the
  Render/Vercel deployment path.
