# Car Deal Finder

An AI assistant that helps everyday car buyers find, understand, and evaluate
used-car listings — with evaluations that show how reliable it is.

> Status: **Milestone 1 (foundation)** — API, database, ingestion, tests, CI.

## Roadmap

1. **Foundation** — FastAPI, Postgres, schema, idempotent CSV import, tests, CI ✅
2. **Data pipeline** — collector for an official listings API, dedupe, price tracking
3. **AI engineering core** — structured extraction (Pydantic-validated), eval suite,
   natural-language search, deal-explainer agent, cost logging
4. **Enablement layer** — simple UI, deal digest, prompt library, user guide,
   adoption write-up
5. **Ship** — deploy, architecture diagram, eval results, demo video

## Run it

With Docker (starts Postgres, loads sample data, serves the API):

```bash
docker compose up --build
```

Then open http://localhost:8000/docs for the interactive API.

Without Docker (needs a local Postgres):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env              # edit DATABASE_URL if needed
python -m deal_finder.seed data/seed_listings.csv
uvicorn deal_finder.main:app --reload
```

## Test

```bash
pytest -v
ruff check .
```

Tests use an in-memory SQLite database, so no Postgres is needed.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/listings` | Search by `make`, `model`, `max_price`, `max_mileage`, `min_year` (sorted by price) |
| GET | `/listings/{id}` | One listing with its price history |
| POST | `/listings` | Create or update a listing (records price changes) |

## Design notes

- **Upserts keyed on `(source, source_id)`** make imports safe to re-run and let
  the app track price drops over time.
- **`listing_analysis` stores `model_name` and `prompt_version`** so every AI
  output can be traced to the exact model and prompt that produced it — this is
  what makes evals meaningful in Milestone 3.
- **Data sources are swappable.** `data/seed_listings.csv` is invented sample
  data; real listings will come from an API whose terms permit this use.
