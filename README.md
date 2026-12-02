# PipelineMedic

Autonomous AI data pipeline investigation and controlled recovery platform.

## Documentation

- [Product Requirements](PRODUCT_REQUIREMENTS.md)
- [Engineering Implementation Plan](ENGINEERING_PLAN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Development Progress](docs/DEVELOPMENT_PROGRESS.md)

## Backend Setup (Phase 0)

1. Navigate to the backend directory:
   ```powershell
   cd backend
   ```
2. Copy the environment template and set your Neon PostgreSQL `DATABASE_URL`:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Install dependencies with `uv`:
   ```powershell
   uv sync
   ```
4. Run the API server:
   ```powershell
   uv run uvicorn app.main:app --reload
   ```
5. Run tests and linting:
   ```powershell
   uv run pytest
   uv run ruff check .
   ```
