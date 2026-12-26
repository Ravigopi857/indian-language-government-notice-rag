# BharatDocs AI

**BharatDocs AI** is a production-grade multilingual Indian Government Document Intelligence SaaS platform designed to help legal teams, compliance officers, policy analysts, enterprises, and public-sector workflows ingest, inspect, search, and verify official Indian government documents—such as gazette notifications, ministry circulars, tenders, regulatory orders, and statutory forms—across regional and official languages.

> **Current Milestone:** Phase 1 — Repository & Engineering Foundation
> This repository currently establishes the core backend/frontend architecture, configuration management, structured logging, centralized exception handling, health-check endpoints, and automated foundational tests. OCR, embeddings, vector databases, and RAG pipelines are intentionally deferred to subsequent phases.

---

## Core Platform Capabilities (Roadmap)

- **Multilingual Document Ingestion:** Structured intake and normalization for scanned and digital Indian government PDFs across English, Hindi, and scheduled regional languages.
- **Layout-Aware Document Intelligence:** Extraction of clauses, tables, annexures, dates, issuing authorities, and notification identifiers while preserving document provenance.
- **Grounded Citation-First Retrieval:** Cross-lingual search and question answering anchored strictly to verified source spans and page numbers.
- **Auditability & Data Hygiene:** Deterministic configuration, request-correlated structured logs, strict file/secret isolation, and verifiable system health checks.
- **Resource-Conscious Footprint:** Designed to develop and operate smoothly on Windows workstations with 8 GB RAM using lightweight, open-source tooling.

---

## Technology Stack (Phase 1)

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Backend API** | Python 3.12, FastAPI, Uvicorn | High-performance async REST API and OpenAPI schema generation |
| **Configuration & Validation** | Pydantic v2, `pydantic-settings` | Typed, fail-fast environment configuration and request/response schemas |
| **Frontend UI** | React 18, TypeScript, Vite | Lightweight, fast SPA foundation with typed API integration |
| **Testing & Quality** | `pytest`, `httpx`, `ruff`, Vitest, Testing Library | Automated unit/integration tests and static linting |

---

## Repository Layout

```text
BharatDocs AI/
├── backend/       # FastAPI application, centralized core foundations, and pytest suite
├── frontend/      # React + TypeScript + Vite SPA and Vitest suite
├── docs/          # Architecture, setup guide, and project structure reference
├── scripts/       # Windows PowerShell developer helper scripts
├── .env.example   # Safe placeholder environment variables
├── .gitignore     # Exclusions for secrets, PDFs, logs, environments, and build artifacts
└── README.md
```

For full details, see [docs/project-structure.md](docs/project-structure.md).

---

## Quick Start (Windows PowerShell)

### 1. Configure Environment

```powershell
Copy-Item .env.example .env
```

### 2. Start the Backend API

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Verify backend health in a browser or PowerShell:
- Liveness: `http://127.0.0.1:8000/api/v1/health`
- Readiness: `http://127.0.0.1:8000/api/v1/health/ready`
- API Docs: `http://127.0.0.1:8000/docs`

### 3. Start the Frontend App

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` (or `http://localhost:5173`) to view the application and live backend health status indicator.

### 4. Run Tests

```powershell
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

---

## Documentation

- [Architecture Overview](docs/architecture.md)
- [Development Setup Guide](docs/development-setup.md)
- [Project Structure Reference](docs/project-structure.md)

---

## Security & Repository Hygiene

- Never commit `.env` files, API keys, certificates, or credentials.
- Never commit uploaded PDFs, raw documents, or generated storage artifacts (`*.pdf`, `data/`, `uploads/`, `logs/` are excluded in `.gitignore`).

