# SmartVeg deployment guide

## Recommended hosting layout

Deploy the Next.js frontend and FastAPI backend as separate services from this
repository:

| Component | Host | Repository root | Runtime |
| --- | --- | --- | --- |
| Frontend | Vercel | `frontend` | Next.js |
| Backend | Render Web Service | `backend` | Python 3.11 |
| Database | MongoDB Atlas | N/A | Remote MongoDB |
| Image storage | Cloudinary | N/A | Remote object storage |

This split matches the backend's declared Python requirement (`>=3.11,<3.12`).
Vercel's current Python runtime supports Python 3.12 and later, so don't deploy
this backend to Vercel unless its Python support range and dependencies are
updated and tested.

Docker Compose is for local development only. It starts a local MongoDB,
mounts source code, and seeds public demo accounts; do not expose it to the
internet.

## 1. Configure MongoDB Atlas

1. Create separate preview and production databases (or clusters), with
   separate least-privilege database users.
2. Configure Atlas Network Access for the Render backend. Allow the service's
   outbound IP addresses where possible. If a temporary broad IP rule is
   unavoidable, use unique database-scoped credentials and restrict the rule
   before production.
3. Set `MONGODB_URL` in the Render dashboard to the corresponding Atlas URI.
   Keep it out of source control, build logs, and `NEXT_PUBLIC_*` variables.
   URL-encode special characters in credentials.
4. Put the intended database name in the URI path, or set
   `MONGODB_DATABASE` separately for preview and production.

The local default `mongodb://localhost:27017/smartveg` is only for development.
Preview and production settings reject localhost MongoDB URLs.

## 2. Deploy the FastAPI backend to Render

Create a Render **Web Service** from this repository and configure:

| Setting | Value |
| --- | --- |
| Root Directory | `backend` |
| Language | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |

[`backend/.python-version`](backend/.python-version) pins the service to Python
3.11.11, matching `backend/pyproject.toml`. The runtime requirements are kept
lightweight; optional PyTorch, OpenCV, and OR-Tools are in
`requirements-ml.txt` and are not installed by the hosted service.

Set these variables in the Render dashboard, separately for preview and
production services:

| Variable | Required value |
| --- | --- |
| `ENVIRONMENT` | `preview` or `production` |
| `MONGODB_URL` | The environment's Atlas URI |
| `MONGODB_DATABASE` | The environment's database name |
| `JWT_SECRET_KEY` | A unique, strong secret for this environment |
| `DEBUG` | `false` |
| `API_V1_PREFIX` | `/api` |
| `CORS_ORIGINS` | Exact deployed frontend origin(s), comma-separated |
| `CORS_ORIGIN_REGEX` | Optional anchored regex for Vercel preview URLs |
| `STORAGE_BACKEND` | `cloudinary` |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret |
| `OPENROUTER_API_KEY` | Secret OpenRouter API key for the chatbot |
| `OPENROUTER_MODEL` | Optional model ID (default: `openai/gpt-4o-mini`) |
| `FIREBASE_PROJECT_ID` | Firebase project ID used for Google sign-in and email verification |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Private Firebase service-account JSON |

Firebase email/password registration uses Firebase's native verification link;
it does not require SMTP credentials. Enable Email/Password in Firebase
Authentication and add each frontend domain to Firebase Authorized domains.
Google sign-in also uses Firebase. OAuth providers that use backend callbacks
need their corresponding provider credentials and deployed callback URLs.
Keep the OpenRouter key in the backend service environment, never in the
frontend or a `NEXT_PUBLIC_*` variable. Keep the Firebase service-account JSON
private on the backend as well.

After deployment, note the Render service URL and verify
`https://<backend-host>/health` returns
`{"status":"healthy","database":"mongodb"}`.

Render instances have ephemeral local filesystems. Use Cloudinary (or another
remote object store) for uploads; do not use local storage for deployed
environments. AI uses its labelled demo mode unless you choose a separate
compatible ML hosting target.

## 3. Deploy the Next.js frontend to Vercel

1. Import the same repository as a Vercel project and set **Root Directory** to
   `frontend`, using the Next.js preset.
2. Set `NEXT_PUBLIC_API_BASE_URL` in Vercel's Preview and Production
   environments. It is a public URL, not a secret:
   - Preview: `https://<backend-preview-host>/api`
   - Production: `https://<backend-production-host>/api`
3. Configure the Firebase web-app variables from `frontend/.env.example` in
   Vercel. These values are public client configuration. Enable Google in
   Firebase Authentication and add the Vercel domain to Authorized domains.
4. Set `FIREBASE_PROJECT_ID` and the private
   `FIREBASE_SERVICE_ACCOUNT_JSON` on the Render backend. The backend verifies
   Firebase ID tokens before issuing SmartVeg access tokens.
5. Create separate preview and production backend services (or otherwise
   isolate their databases and credentials). Set the corresponding frontend
   URL in the backend's `CORS_ORIGINS`.
6. Optionally configure an anchored `CORS_ORIGIN_REGEX` on the preview backend
   for Vercel-generated preview URLs. Replace the project slug and team suffix
   to match your actual Vercel URLs; do not use an unrestricted wildcard.
7. Redeploy after changing `NEXT_PUBLIC_API_BASE_URL`; Next.js bundles this
   value at build time.

## 4. Verify the deployment

For each environment:

1. Confirm the backend `/health` endpoint is healthy.
2. Open the frontend and test login and one authenticated API request.
3. Test an image upload and confirm it persists in Cloudinary.
4. Check browser network errors for incorrect API URLs or CORS failures.
5. Test Firebase email-link verification after enabling Email/Password and
   authorizing the frontend domain. No SMTP settings are required. Test OAuth
   only after configuring its provider.

Seed only the preview Atlas database from a trusted machine by setting its
`MONGODB_URL` and `MONGODB_DATABASE`, then running `python -m app.seed` from
`backend`. Never seed production. Seeded demo accounts use a shared documented
password, so keep that data isolated from production.

## Production notes

- Keep preview and production databases, JWT secrets, and storage credentials
  separate. Store secrets only in the hosting dashboards.
- Configure Atlas access for the backend host's outbound IPs; don't use a
  broad network allowlist as the permanent production configuration.
- Keep backups and test restore procedures.
- Vercel and Render have request, duration, and instance limits. Use a separate
  worker or compatible service for large uploads, long-running jobs, or full ML.
