# SmartVeg Vercel preview and production

The frontend and FastAPI backend are separate Vercel projects in this
repository. MongoDB is remote MongoDB Atlas; deployed services must not use the
local MongoDB or API defaults.

The Docker Compose setup is for local development only. It publishes MongoDB,
mounts source code, and seeds public demo accounts. Do not expose it to the
internet.

## 1. Create remote Atlas databases

1. Create an Atlas cluster and separate preview and production databases (or
   separate clusters). Use separate, least-privilege database users for preview
   and production.
2. Configure Atlas Network Access for the Vercel backend. Prefer Vercel static
   egress, VPC peering, or a private endpoint when available. Serverless preview
   egress is not necessarily a fixed IP; avoid a broad `0.0.0.0/0` rule where
   possible. If a temporary broad rule is unavoidable, use strong unique
   credentials, database-scoped roles, TLS, and rotate/restrict it before
   production.
3. Copy the Atlas connection URI into Vercel as the secret environment variable
   `MONGODB_URL`. Do not put the URI in `.env`, source control, build logs, or
   `NEXT_PUBLIC_*` variables. URL-encode special characters in credentials.
4. Put the intended database name in the Atlas URI path, or configure
   `MONGODB_DATABASE` separately for preview and production (it is the fallback
   when the URI has no database path).

The local default `mongodb://localhost:27017/smartveg` is only for local
development. Preview/production settings reject localhost MongoDB URLs.

## 2. Deploy the FastAPI backend to Vercel

1. Import the repository as a Vercel project and set **Root Directory** to
   `backend`. Use the **Other** framework preset. Vercel detects the FastAPI
   application from `pyproject.toml` (`app.main:app`); the file also constrains
   the runtime to Python 3.11.
2. Use the default install/build settings. `requirements.txt` contains the
   lightweight serverless runtime dependencies. The optional PyTorch,
   OpenCV, and OR-Tools stack is in `requirements-ml.txt` and should not be
   installed in the Vercel function bundle.
3. Set Preview and Production environment variables in the Vercel dashboard.
   Keep secret values scoped separately:

   | Variable | Preview | Production |
   | --- | --- | --- |
   | `ENVIRONMENT` | `preview` | `production` |
   | `MONGODB_URL` | Atlas preview URI | Atlas production URI |
   | `MONGODB_DATABASE` | Preview database name | Production database name |
   | `JWT_SECRET_KEY` | Unique preview secret | Different production secret |
   | `DEBUG` | `false` | `false` |
   | `API_V1_PREFIX` | `/api` | `/api` |
   | `CORS_ORIGINS` | Exact production frontend origin | Exact production frontend origin |
   | `CORS_ORIGIN_REGEX` | Anchored regex for this frontend's Vercel preview URLs | Optional |
   | `STORAGE_BACKEND` | `cloudinary` | `cloudinary` |
   | `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Preview storage credentials | Production storage credentials |
   | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL` | Preview email service (optional) | Production email service |
   | `SMTP_STARTTLS` | `true` when required by the provider | `true` when required by the provider |

   Example preview origin regex (replace the project slug if needed):

   ```text
   ^https://smartveg-frontend(?:-git-[a-z0-9-]+)?-[a-z0-9-]+\.vercel\.app$
   ```

   CORS origins are checked at startup; a missing remote MongoDB URI, default
   JWT secret, localhost origin, or local-only storage setting prevents a
   deployed environment from starting.
4. Deploy the backend and note its Vercel URL. Confirm
   `https://<backend-preview-host>/health` returns
   `{"status":"healthy","database":"mongodb"}`.

Vercel runs FastAPI as a Python Function. The synchronous PyMongo client is
created once per warm function instance and reused across requests. Functions
are ephemeral: local disk is not persistent, so use Cloudinary (or another
remote object store) for uploads. Keep the optional ML stack out of this
serverless deployment; AI uses its labelled demo mode unless you choose a
separate compatible ML hosting target.

## 3. Deploy the Next.js frontend to Vercel

1. Create a second Vercel project from the same repository with **Root
   Directory** set to `frontend` and the Next.js preset.
2. Set `NEXT_PUBLIC_API_BASE_URL` for both Vercel environments. It is a public
   URL, not a secret:
   - Preview: `https://<backend-preview-host>/api`
   - Production: `https://<backend-production-host>/api`
3. Use a stable backend preview branch URL/domain for the frontend's Preview
   environment. For example, deploy a `preview` branch in the backend project
   and use that branch's Vercel URL for frontend previews. Set the matching
   backend preview origin regex above. Production frontend builds must use the
   production backend URL.
4. Redeploy after changing `NEXT_PUBLIC_API_BASE_URL`; Next.js bundles this
   value at build time. The frontend intentionally has no localhost API
   fallback outside local development.

## 4. Preview data and verification

For administrator workflows, seed the preview Atlas database once from a
trusted machine with the preview `MONGODB_URL` and `MONGODB_DATABASE` set in
its environment, then run `python -m app.seed` from `backend`. Never seed
production. Demo accounts use the documented demo password, so keep seeded
preview data isolated from production.

Verify the backend `/health`, frontend login, CORS preflight, one API request,
and upload persistence. Email OTP requires valid SMTP credentials; OAuth
requires the provider credentials and redirect URLs to be configured separately.

## 5. Vercel and Atlas constraints

- Vercel's request-size, function-duration, and bundle-size limits apply.
  Keep uploads within the platform's current request limit and send them to
  Cloudinary; use a separate service for large uploads, long jobs, or full ML.
- Vercel function filesystems are ephemeral and should not be used for durable
  uploads or database state.
- Atlas must accept connections from the deployed function. Preview and
  production need independently scoped database credentials and data.
- Configure the exact frontend preview/production origins; do not use an
  unrestricted CORS wildcard with credentials.
- Keep backups and test restore procedures. Rotate secrets through Vercel and
  Atlas dashboards without committing or printing them.
