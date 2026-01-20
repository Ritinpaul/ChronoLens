# ChronoLens

ChronoLens is an AI observability service for monitoring model decision quality and intelligence degradation over time. It ingests model outputs and ground truth, computes deterministic quality metrics, runs LLM-based adjudication, and provides APIs designed for real-time monitoring pipelines.

## Key Capabilities

- Ingest prediction events and delayed ground-truth adjudications
- Link predictions to truth data for measurable quality tracking
- Compute deterministic metrics: accuracy, precision, recall, F1, calibration error
- Run LLM-as-a-judge scoring with structured rationale output
- Validate judge quality against a gold benchmark set
- Expose API endpoints suitable for dashboard and automation workflows

## Tech Stack

- Language: Python 3.12+
- API Framework: FastAPI
- Persistence: SQLAlchemy + PostgreSQL (SQLite-compatible for local tests)
- Judge Engine: OpenAI API with resilient local heuristic fallback
- Tooling: Pytest, Ruff, Docker Compose

## Repository Layout

```
.
|- app/
|  |- api/            # FastAPI routes
|  |- ingest/         # Ingestion schemas and service logic
|  |- evaluation/     # Deterministic metric engine
|  |- judge/          # Prompting, client integration, calibration
|  `- db/             # ORM models and session/bootstrap
|- data/sample/       # Gold benchmark datasets
|- scripts/           # Schema bootstrap and validation scripts
|- tests/             # Unit and integration tests
|- docker-compose.yml
`- pyproject.toml
```

## Quick Start

### 1. Install dependencies

```bash
pip install -e .[dev]
```

### 2. Configure environment

```bash
copy .env.example .env
```

Environment variables:

| Variable | Purpose | Example |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy database connection | `postgresql+psycopg://postgres:postgres@localhost:5432/chronolens` |
| `OPENAI_API_KEY` | OpenAI API key for judge runs | `sk-...` |
| `OPENAI_MODEL` | Judge model name | `gpt-4.1-mini` |
| `JUDGE_THRESHOLD` | Pass/fail threshold for judge verdict | `0.5` |

### 3. Initialize schema

```bash
python scripts/run_migrations.py
```

### 4. Run API

```bash
uvicorn app.main:app --reload
```

Health check:

```text
GET /health
```

## API Surface

### Ingestion

- `POST /ingest/predictions`
- `POST /ingest/ground-truth`

### Evaluation

- `POST /evaluate/run`

### Judge Intelligence

- `POST /judge/run`
- `POST /judge/validate`

## Local Validation

Run judge benchmark calibration using the sample gold dataset:

```bash
python scripts/validate_judge.py
```

## Quality Checks

```bash
ruff check .
pytest
```

## Docker Compose

```bash
docker compose up --build
```

This starts:

- `postgres` on port `5432`
- `api` on port `8000`

## Notes

- ChronoLens supports local heuristic judge fallback when `OPENAI_API_KEY` is not configured.
- SQLite can be used for fast local testing; PostgreSQL is recommended for realistic workloads.
