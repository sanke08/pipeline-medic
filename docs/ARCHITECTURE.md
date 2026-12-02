# PipelineMedic Architecture

## Modular Monolith Structure

```text
pipeline-medic/
├── backend/
│   ├── app/
│   │   ├── api/            # FastAPI route handlers by domain
│   │   ├── core/           # Settings, centralized exceptions, shared primitives
│   │   ├── database/       # SQLAlchemy Base, engine, session management
│   │   ├── models/         # SQLAlchemy ORM models (Phase 1+)
│   │   ├── schemas/        # Pydantic request/response schemas (Phase 1+)
│   │   ├── services/       # Deterministic business logic (Phase 1+)
│   │   ├── repositories/   # Database access layer (Phase 1+)
│   │   ├── agents/         # Gemini investigation agent (Phase 7+)
│   │   ├── tools/          # Deterministic agent tools (Phase 5/7+)
│   │   ├── workflows/      # Temporal durable workflows (Phase 8+)
│   │   ├── recovery/       # Recovery planning & sandbox executor (Phase 10/12+)
│   │   ├── verification/   # Independent data verification (Phase 13+)
│   │   ├── knowledge/      # Operational knowledge & history (Phase 9+)
│   │   ├── evaluation/     # Benchmark & evaluation suite (Phase 15+)
│   │   └── logging/        # Structured JSON/text logging
│   ├── migrations/         # Alembic migrations
│   ├── tests/              # Pytest test suite
│   ├── scripts/            # Operational & seed scripts
│   ├── alembic.ini
│   ├── pyproject.toml
│   └── .env.example
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── database/
│   ├── workflows/
│   ├── decisions/
│   ├── ARCHITECTURE.md
│   └── DEVELOPMENT_PROGRESS.md
├── ENGINEERING_PLAN.md
└── PRODUCT_REQUIREMENTS.md
```
