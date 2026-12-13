# SmartVeg: Step-by-Step Run Guide

This guide uses Windows PowerShell commands. The project has a Next.js frontend and a FastAPI backend.

## 1. Prerequisites

Install one of the following setups:

- **Docker method:** Docker Desktop
- **Local method:** Python 3.11+, Node.js 20+, and npm

Open PowerShell in the project root:

```powershell
cd E:\SmartVeg
```

## 2. Choose an Environment

### Option A: Run with Docker (Recommended)

1. Create a local environment file in the repository root if one does not exist:

```powershell
if (-not (Test-Path .env)) { New-Item -Path .env -ItemType File }
```

Keep `.env` out of source control. Add a unique `JWT_SECRET_KEY` for any shared
environment; backend settings and defaults are in
`backend\app\core\config.py`.

2. Build and start all services:

```powershell
docker compose up --build
```

Docker Compose starts MongoDB, seeds demo data, starts the backend, and starts the frontend.

3. Open the application:

| Service               | Address                      |
| --------------------- | ---------------------------- |
| Frontend              | http://localhost:3000        |
| Backend API           | http://localhost:8000        |
| Swagger documentation | http://localhost:8000/docs   |
| Health check          | http://localhost:8000/health |

4. Stop the services:

```powershell
docker compose down
```

To remove database and uploaded-file data as well:

```powershell
docker compose down -v
```

### Option B: Run Locally

#### 3. Configure the Backend

1. Open a terminal in the project root and enter the backend folder:

```powershell
cd E:\SmartVeg\backend
```

2. Create a virtual environment:

```powershell
python -m venv .venv
```

3. Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run this once:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

4. Install backend dependencies:

For the lightweight development setup:

```powershell
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

For the full AI and route-optimization dependencies:

```powershell
pip install -r requirements-ml.txt
```

5. Ensure the repository-root `.env` exists:

```powershell
if (-not (Test-Path ..\.env)) { New-Item -Path ..\.env -ItemType File }
```

The backend reads settings from this repository-root file. Keep any existing
settings and add or update only the values you need.

To enable the chatbot, add your OpenRouter settings to that same file:

```text
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
```

Keep the API key private and do not add a `NEXT_PUBLIC_` prefix. Restart the
backend after adding it. The model can be changed to any model ID enabled for
your OpenRouter account.

The backend uses MongoDB. For a local MongoDB server, start the Compose database
from the repository root:

```powershell
docker compose up -d mongo
```

The default connection is `mongodb://localhost:27017/smartveg`. Override it by
setting `MONGODB_URL` (and optionally `MONGODB_DATABASE`) in the repository-root
`.env`.

6. Seed demonstration data (optional):

```powershell
python -m app.seed
```

7. Start the backend:

```powershell
uvicorn app.main:app --reload
```

Keep this terminal open. The API will be available at http://localhost:8000.

#### 4. Configure and Start the Frontend

1. Open a second PowerShell terminal.
2. Enter the frontend folder:

```powershell
cd E:\SmartVeg\frontend
```

3. Install frontend dependencies:

```powershell
npm install
```

4. Ensure the repository-root `.env` contains:

```text
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
NEXT_PUBLIC_MAP_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
```

The frontend reads these values from the repository-root `.env`; it does not use
`frontend/.env.local`.

5. Start the frontend development server:

```powershell
npm run dev
```

Open http://localhost:3000 in a browser.

## 5. Demo Login Credentials

The seed command creates demonstration accounts.

The administrator uses:

```text
Admin@smvg
```

Facility operators use:

```text
Fac@Oprs
```

Common accounts:

| Role              | Email                     |
| ----------------- | ------------------------- |
| Administrator     | admin@smartveg.dev        |
| Facility Operator | operator1@smartveg.dev    |
| Driver            | driver1@smartveg.dev      |
| Distributor       | distributor1@smartveg.dev |

Additional seeded accounts are listed in `README.md`.

## 6. Verify the Installation

Open these URLs:

- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health
- API documentation: http://localhost:8000/docs

Stop local processes with `Ctrl+C` in each terminal.

## 7. Optional Tests and Build Checks

Backend tests:

```powershell
cd E:\SmartVeg\backend
.venv\Scripts\python.exe -m pytest -q
```

Frontend lint:

```powershell
cd E:\SmartVeg\frontend
npm run lint
```

Frontend production build:

```powershell
npm run build
npm start
```

## 8. Deploy a Vercel Preview

The preview environment uses remote services; it must not use the local
`localhost` API or MongoDB defaults.

1. Create a MongoDB Atlas preview database and a restricted database user.
   Store the Atlas URI in Vercel as `MONGODB_URL` (not in source control), and
   set `MONGODB_DATABASE=smartveg_preview`.
2. Create a Vercel backend project from this repository with root directory
   `backend`. Set preview environment variables including `ENVIRONMENT=preview`,
   `MONGODB_URL`, `MONGODB_DATABASE`, a unique `JWT_SECRET_KEY`,
   `STORAGE_BACKEND=cloudinary`, Cloudinary credentials, and the frontend
   origins in `CORS_ORIGINS` / `CORS_ORIGIN_REGEX`.
3. Create a Vercel frontend project with root directory `frontend`. Set its
   Preview `NEXT_PUBLIC_API_BASE_URL` to the backend preview URL ending in
   `/api`, and its Production value to the backend production URL ending in
   `/api`.
4. Deploy both projects and verify the backend's `/health`, the frontend login,
   and image upload. Configure production variables and a separate Atlas
   database before promoting to production.

See `DEPLOYMENT.md` for exact Vercel project settings, Atlas network access,
preview CORS, and serverless storage constraints.
