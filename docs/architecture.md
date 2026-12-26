# Architecture Overview

## 1. Design Goals

BharatDocs AI is architected as a modular, local-first-capable SaaS platform for multilingual Indian government document intelligence:

- **Clear Separation of Concerns:** The FastAPI backend (`backend/app`) and React SPA (`frontend/src`) communicate strictly over versioned REST JSON endpoints (`/api/v1/...`).
- **Resource Efficiency (8 GB RAM Target):** Phase 1 uses lightweight open-source dependencies with minimal idle memory overhead and avoids pre-loading heavy ML runtimes.
- **Windows Compatibility:** Path handling uses `pathlib.Path`, file logging avoids non-Windows locking pitfalls, and helper scripts target Windows PowerShell.
- **Operational Observability:** Every HTTP request receives a correlation ID (`X-Request-ID`), structured logging, and consistent error responses.

---

## 2. Phase 1 System Architecture

```text
+-----------------------------------+          HTTP / JSON           +--------------------------------------+
|       React + Vite Frontend       |  <-------------------------->  |           FastAPI Backend            |
|  - Typed env config (env.ts)      |   GET /api/v1/health           |  - app.main (lifespan & middleware)  |
|  - apiClient (fetch + error norm) |   GET /api/v1/health/ready     |  - app.core.config (Settings)        |
|  - SystemStatusBadge              |                                |  - app.core.logging (Request ID)     |
+-----------------------------------+                                |  - app.core.exceptions (AppError)    |
                                                                     |  - app.api.v1.health                 |
                                                                     +------------------+-------------------+
                                                                                        |
                                                                                        v
                                                                     +--------------------------------------+
                                                                     |        Local Filesystem Paths        |
                                                                     |  - data/, data/uploads/, logs/       |
                                                                     |  (Git-ignored, created on startup)   |
                                                                     +--------------------------------------+
```

---

## 3. Backend Core Foundations

### Centralized Configuration (`app/core/config.py`)
- Built on `pydantic-settings` (`BaseSettings`) reading environment variables and optional root `.env` files.
- Validates critical parameters at startup: `APP_ENV`, `LOG_LEVEL`, `LOG_FORMAT`, `API_PORT`, `CORS_ORIGINS`, and storage paths.
- Exposes cached access via `get_settings()` with explicit cache clearing support for isolated testing.

### Structured Logging (`app/core/logging.py`)
- Supports human-readable `text` logs for local development and structured `json` logs for production log aggregators.
- Uses a `contextvars.ContextVar` to attach `request_id` automatically to every log line emitted during an HTTP request.
- Supports console streaming plus rotating file output (`RotatingFileHandler`) under the configured `LOG_DIR`.

### Centralized Exception Handling (`app/core/exceptions.py`)
- Defines a typed application exception hierarchy rooted at `AppError` (e.g., `ConfigurationError`, `ValidationError`, `NotFoundError`, `ServiceUnavailableError`).
- Registers FastAPI exception handlers for `AppError`, `RequestValidationError`, `StarletteHTTPException`, and unhandled `Exception` instances.
- Guarantees a consistent JSON error payload containing `error.code`, `error.message`, `error.details`, and `request_id` without leaking stack traces in non-debug mode.

### Health & Readiness (`app/api/v1/health.py`)
- `GET /api/v1/health`: Lightweight liveness probe returning service status, application name, version, environment, and UTC timestamp.
- `GET /api/v1/health/ready`: Readiness probe verifying local runtime directories (`DATA_DIR`, `UPLOAD_DIR`, and `LOG_DIR` when file logging is enabled) are accessible.

---

## 4. Frontend Foundation

- **Typed Environment (`src/config/env.ts`):** Normalizes `VITE_APP_NAME`, `VITE_API_BASE_URL`, and `VITE_API_V1_PREFIX` with safe defaults.
- **API Client (`src/services/apiClient.ts`):** Lightweight `fetch` wrapper with request timeout via `AbortController`, structured error parsing (`ApiClientError`), and typed health check requests.
- **Health Status UI (`src/components/SystemStatusBadge.tsx` & `src/App.tsx`):** Displays real-time backend connectivity, environment/version metadata from `/api/v1/health`, and clear offline/error diagnostics when the API is unreachable.

---

## 5. Planned Extension Points (Phase 2+)

The following areas are intentionally kept clean and unimplemented in Phase 1:
- `backend/app/services/`: Reserved for document ingestion, OCR, text normalization, chunking, embeddings, and RAG orchestration in later phases.
- Storage and vector integrations: Will plug into `Settings` and `health/ready` checks as they are introduced.

