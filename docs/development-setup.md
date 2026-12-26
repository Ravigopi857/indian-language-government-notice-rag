# Development Setup Guide

This guide covers setting up BharatDocs AI locally on Windows (and cross-platform environments) within an 8 GB RAM budget.

---

## 1. Prerequisites

- **Python:** 3.12 (3.11+ supported)
- **Node.js:** 20 LTS or 24+ (with `npm`)
- **Git:** 2.40+
- **Shell:** Windows PowerShell 5.1+ (or PowerShell 7)

Verify installed versions:

```powershell
python --version
node --version
npm --version
git --version
```

---

## 2. Environment Variables

Create a local `.env` file from the template at the repository root:

```powershell
Copy-Item .env.example .env
```

Key defaults in `.env.example`:
- `API_HOST=127.0.0.1` and `API_PORT=8000`
- `CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173`
- `DATABASE_URL=sqlite:///./data/bharatdocs.db` (stored outside tracked source; PostgreSQL URLs supported)
- `STORAGE_BACKEND=local` and `STORAGE_DIR=data/storage`
- `LOG_FORMAT=text` (change to `json` for structured JSON logs)
- `VITE_API_BASE_URL=http://127.0.0.1:8000`

> **Important:** Never commit `.env`, API keys, certificates, or PDF documents to Git.

---

## 3. Backend Setup (FastAPI)

Create and activate an isolated virtual environment inside `backend/`:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
```

Run database migrations (creates/updates the local SQLite schema):

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
```

Run the FastAPI development server:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Or use the helper script from the repository root:

```powershell
.\scripts\dev-backend.ps1
```

---

## 4. Frontend Setup (React + Vite)

Install Node dependencies inside `frontend/`:

```powershell
cd frontend
npm install
npm run dev
```

Or from the repository root:

```powershell
.\scripts\dev-frontend.ps1
```

The Vite dev server starts at `http://127.0.0.1:5173` (or `http://localhost:5173`).

---

## 5. Verification & Tests

### Backend Tests & Linting

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest -v
ruff check app tests
```

### Frontend Tests, Type-Check & Production Build

```powershell
cd frontend
npm test
npm run typecheck
npm run build
```

### Live Health Check Script

With the backend running:

```powershell
.\scripts\check-health.ps1
```

---

## 6. Windows & 8 GB RAM Tips

- Run Uvicorn with a single worker (`--workers 1`, the default) during local development to minimize memory usage.
- Keep `LOG_FILE_ENABLED=true` with default rotating limits (`5 MB` x `3` backups) so disk usage remains bounded.
- Close unused browser tabs when running Vite dev server alongside backend tests.

