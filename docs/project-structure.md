# Project Structure Reference

This document maps every directory and file in the Phase 1 BharatDocs AI repository.

```text
BharatDocs AI/
├── .env.example                       # Placeholder environment variables (safe to commit)
├── .gitignore                         # Ignores .env, secrets, PDFs, logs, venvs, node_modules, builds
├── README.md                          # Product overview and quick-start guide
│
├── backend/                           # FastAPI Backend Service
│   ├── pyproject.toml                 # Project metadata, pytest, and ruff configuration
│   ├── requirements.txt               # Core runtime dependencies
│   ├── requirements-dev.txt           # Testing and linting dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI app factory, lifespan, middleware, router mounting
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py          # Aggregates v1 API routes
│   │   │       └── health.py          # Liveness (/health) and readiness (/health/ready) endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py              # Centralized Settings via pydantic-settings
│   │   │   ├── exceptions.py          # Typed AppError hierarchy and FastAPI exception handlers
│   │   │   └── logging.py             # Console/rotating file logging with X-Request-ID correlation
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── common.py              # Standard API error envelope schemas
│   │   │   └── health.py              # Health and readiness response schemas
│   │   ├── services/
│   │   │   └── __init__.py            # Reserved for Phase 2+ ingestion, OCR, and RAG services
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── paths.py               # Cross-platform directory resolution and initialization
│   └── tests/                         # Backend pytest suite
│       ├── __init__.py
│       ├── conftest.py                # Isolated test settings and TestClient fixtures
│       ├── test_config.py             # Configuration loading and validation tests
│       ├── test_exceptions.py         # Exception hierarchy and error envelope tests
│       ├── test_health.py             # Health & readiness endpoint tests
│       └── test_logging.py            # Logging formatting and request-ID propagation tests
│
├── frontend/                          # React + TypeScript + Vite Frontend
│   ├── index.html                     # SPA entry HTML
│   ├── package.json                   # Frontend dependencies and npm scripts
│   ├── tsconfig.json                  # TypeScript compiler configuration
│   ├── tsconfig.app.json              # TypeScript configuration for application source
│   ├── tsconfig.node.json             # TypeScript configuration for Vite/Vitest configs
│   ├── vite.config.ts                 # Vite dev/build configuration
│   ├── vitest.config.ts               # Vitest test runner configuration
│   └── src/
│       ├── main.tsx                   # React root mount
│       ├── App.tsx                    # Phase 1 workspace shell with live backend health status
│       ├── index.css                  # Base styling and accessible theme variables
│       ├── vite-env.d.ts              # Vite client environment type declarations
│       ├── config/
│       │   └── env.ts                 # Typed frontend environment configuration
│       ├── types/
│       │   └── health.ts              # Health check and API error TypeScript interfaces
│       ├── services/
│       │   └── apiClient.ts           # Fetch wrapper with timeout, JSON parsing, and error handling
│       ├── components/
│       │   └── SystemStatusBadge.tsx  # Live backend health/readiness indicator component
│       └── test/
│           ├── setup.ts               # Vitest + jest-dom test setup
│           └── App.test.tsx           # Component and health integration tests
│
├── docs/                              # Engineering Documentation
│   ├── architecture.md                # System design and core foundation details
│   ├── development-setup.md           # Local environment, run, and test instructions
│   └── project-structure.md           # Directory and module map
│
└── scripts/                           # Developer Automation Scripts (Windows PowerShell)
    ├── dev-backend.ps1                # Starts FastAPI backend via Uvicorn
    ├── dev-frontend.ps1               # Starts Vite frontend dev server
    └── check-health.ps1               # Verifies live backend health and readiness endpoints
```

