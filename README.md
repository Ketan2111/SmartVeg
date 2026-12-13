# SmartVeg

AI-Driven Smart Vegetable Waste Collection and Resource Recovery Management System.

SmartVeg connects vegetable market distributors with collection drivers and
processing facilities so that surplus and spoiled produce is collected, weighed,
transported and converted into compost, biogas or other recovered resources. Every
step of the lifecycle is tracked with timestamps and role-based permissions.

---

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Framer Motion, Lucide, Recharts, React Leaflet, React Hook Form, Zod, Zustand |
| Backend | Python, FastAPI, Pydantic v2, PyMongo, JWT (python-jose), Argon2 (passlib) |
| Database | MongoDB 7.0+ |
| AI / ML | PyTorch, Torchvision, OpenCV, scikit-learn, Google OR-Tools, NumPy, Pandas |
| Maps | React Leaflet + OpenStreetMap tiles + optional OSRM routing |
| File storage | Cloudinary, with a local-disk fallback |
| Deploy | Git / GitHub, Docker, Docker Compose, Vercel (frontend and FastAPI backend) |

---

## User roles

| Role | Responsibilities |
| --- | --- |
| **Distributor** | Register, submit waste requests with a photo, view status history. |
| **Collection Driver** | View the optimized route, confirm pickup with actual weight, confirm delivery. |
| **Market Administrator** | Verify/reject requests, manage vehicles & drivers, optimize routes, manage facilities, view analytics, export reports. |
| **Processing Facility Operator** | Receive delivered batches, record accepted/rejected weights, run processing and log output. |

---

## Waste lifecycle

```
Submitted → Verified → Assigned → Collected → Delivered → Processing → Processed
                                 ↘ Rejected / Exception / Failed Pickup
```

Mandatory stages cannot be skipped. Every transition is recorded in the request's
status history with a timestamp and the acting user. Estimated, actual, received,
accepted, rejected and processed weights are stored in **separate** fields and
never overwrite each other.

---

## Project structure

```
SmartVeg/
├── backend/            # FastAPI application
│   ├── app/
│   │   ├── api/routes/ # 68 REST endpoints across 17 routers
│   │   ├── core/       # config, security, dependencies
│   │   ├── models/     # MongoDB document models and persistence helpers
│   │   ├── schemas/    # Pydantic v2 schemas
│   │   ├── services/   # business logic (workflow, analytics, serializers…)
│   │   ├── routing/    # OR-Tools CVRP optimizer + OSRM client
│   │   ├── ai/         # PyTorch image classifier (+ labelled demo mode)
│   │   ├── main.py     # app entry point
│   │   └── seed.py     # demonstration data seeder
│   ├── pyproject.toml  # Vercel Python runtime entrypoint
│   └── tests/          # pytest suite
├── frontend/           # Next.js application
│   ├── app/            # (public) · (auth) · distributor · driver · facility · admin
│   ├── components/     # UI, layout, charts, maps
│   ├── services/       # typed API client
│   ├── store/          # Zustand auth store
│   └── types/          # shared TypeScript types
├── docker-compose.yml  # MongoDB + backend + frontend
```

---

## Quick start (Docker Compose)

Requires Docker Desktop.

Create a local `.env` in the repository root before starting Compose. Keep it
out of source control and set a unique `JWT_SECRET_KEY`; backend setting names
and defaults are documented in `backend/app/core/config.py`. Compose's MongoDB
service is for local development only.

```bash
docker compose up --build
```

Compose starts MongoDB, waits for it to be healthy, seeds demonstration data and
launches the API and the frontend.

| Service | URL |
| --- | --- |
| Frontend | http://localhost:3000 |
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

---

## Local development

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Windows  (source .venv/bin/activate on macOS/Linux)

pip install -r requirements-dev.txt   # lightweight: no torch/ortools, AI runs in demo mode
# or, for the optional full AI stack:
# pip install -r requirements-ml.txt

python -m app.seed
uvicorn app.main:app --reload
```

The backend reads `.env` from the repository root. Set `MONGODB_URL` to your
MongoDB connection string when it is not available at the local default
`mongodb://localhost:27017/smartveg`. Set `MONGODB_DATABASE` to select a database
name when the URI does not specify one. A database path in `MONGODB_URL` takes
precedence. The backend requires MongoDB to be reachable at startup; it does not
fall back to another database.

### Frontend

```bash
cd frontend
npm install
copy .env.local.example .env.local   # cp on macOS/Linux
npm run dev
```

Frontend runs at http://localhost:3000 and talks to the API at
`NEXT_PUBLIC_API_BASE_URL` (default `http://localhost:8000/api`).

---

## Environment variables

Backend settings and defaults are defined in
[`backend/app/core/config.py`](backend/app/core/config.py). The frontend's
local-only settings are listed in
[`frontend/.env.local.example`](frontend/.env.local.example); production setup
is documented in [`DEPLOYMENT.md`](DEPLOYMENT.md). Important settings include:

| Variable | Purpose |
| --- | --- |
| `MONGODB_URL` | MongoDB connection string (default: `mongodb://localhost:27017/smartveg`) |
| `MONGODB_DATABASE` | MongoDB database name (default: `smartveg`) |
| `JWT_SECRET_KEY` | Token signing key — **change in production** |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `CORS_ORIGIN_REGEX` | Optional anchored regex for Vercel preview frontend origins |
| `STORAGE_BACKEND` | `local` or `cloudinary` |
| `AI_MODEL_PATH` / `AI_DEMO_MODE` | Path to a trained model; demo mode when absent |
| `OSRM_BASE_URL` | Optional routing server; falls back to simulated straight-line routing |
| `OPENROUTER_API_KEY` | Secret OpenRouter key used by the backend chatbot |
| `OPENROUTER_MODEL` | OpenRouter model ID (default: `openai/gpt-4o-mini`) |
| `FIREBASE_PROJECT_ID` | Firebase project used to verify Google sign-in on the backend |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Private service-account JSON for backend ID-token verification |
| `NEXT_PUBLIC_FIREBASE_*` | Firebase web-app configuration used by frontend Google sign-in |
| `NEXT_PUBLIC_API_BASE_URL` | API base URL used by the browser |
| `FIREBASE_PROJECT_ID` | Firebase project used to verify Google and email/password ID tokens |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | Private service-account JSON for backend ID-token verification |
| `NEXT_PUBLIC_FIREBASE_*` | Public Firebase web-app configuration used by the frontend |

The floating chatbot is available throughout the app. Add `OPENROUTER_API_KEY`
to the repository-root `.env` for local development or to the backend hosting
environment in deployment. Keep it server-side; never use a `NEXT_PUBLIC_`
variable for this key. Until configured, the chat widget displays a setup
message.

Google sign-in and email/password registration use Firebase Authentication.
Enable the relevant providers in Firebase Console and add `localhost` and each
deployed frontend domain to Authorized domains. Email/password registration
saves the submitted profile in MongoDB, sends Firebase's native verification
link, and permits SmartVeg login only after the backend validates Firebase's
verified-email claim. SMTP and numeric OTPs are not used for registration
verification. The web-app configuration is public; keep the Firebase
service-account JSON private on the backend and never commit it.

---

## Seed data & demo credentials

`python -m app.seed` (also run automatically by Docker Compose) creates
**simulated, clearly-labelled demonstration data**: 25 distributors, 5 drivers,
3 vehicles, 2 facilities, 3 markets and ~59 waste requests spread across the whole
lifecycle, plus batches and processing records.

Password for **all** seeded accounts: `Password123!`

| Role | Email |
| --- | --- |
| Administrator | `admin@smartveg.dev` |
| Facility Operator | `operator1@smartveg.dev`, `operator2@smartveg.dev` |
| Driver | `driver1@smartveg.dev` … `driver5@smartveg.dev` |
| Distributor | `distributor1@smartveg.dev` … `distributor25@smartveg.dev` |

Seeding is idempotent — it exits early if the database already has data.

## Deployment

Deploy the frontend to Vercel with `frontend` as its root directory, and deploy
the FastAPI backend as a Render Web Service with `backend` as its root
directory. The backend requires Python 3.11, remote MongoDB Atlas, and remote
file storage such as Cloudinary. Set the frontend's
`NEXT_PUBLIC_API_BASE_URL` to the backend URL plus `/api`. See
[`DEPLOYMENT.md`](DEPLOYMENT.md) for environment variables, CORS, preview and
production separation, and deployment verification.

---

## Testing

Backend (uses an isolated MongoDB mock; no MongoDB service is needed):

```bash
cd backend
.venv\Scripts\python.exe -m pytest -q
```

The suite covers authentication, role permissions and the full waste lifecycle
(`tests/test_auth.py`, `tests/test_permissions.py`, `tests/test_workflow.py`).

Frontend build / type check / lint:

```bash
cd frontend
npm run build
npm run lint
```

---

## API overview

Interactive docs are available at http://localhost:8000/docs. The API is grouped
into 17 routers (~68 endpoints) under the `/api` prefix:

`auth` · `users` · `markets` · `distributors` · `waste-requests` · `collections` ·
`vehicles` · `drivers` · `routes` · `facilities` · `processing` · `ai` · `uploads` ·
`analytics` · `notifications` · `audit-logs` · `reports`

Authentication uses JWT access tokens (Bearer) with a refresh token; endpoints are
guarded by role via `require_roles(...)`.

---

## Honest-by-design behaviour

This project deliberately avoids faking capabilities:

- **Dashboard statistics are computed from the database**, never hard-coded.
- **Authentication is real** — Argon2 password hashing and signed JWT tokens.
- **AI classification is labelled.** If no trained model is present the classifier
  runs in clearly-marked demo mode (`is_demo=true` and an explanatory notice);
  demo predictions are never presented as trained-model output.
- **Route optimization** uses OR-Tools CVRP and never exceeds vehicle capacity.
  When routing falls back to straight-line simulation, the response is labelled
  `is_simulated=true`.
- **Workflow transitions** are validated against an explicit state machine; invalid
  transitions are rejected.
- **Weight fields are kept separate** (estimated / actual / received / accepted /
  rejected / processed) so no value silently overwrites another.
#   s m a r t V e g  
 #   s m a r t V e g  
 