FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
COPY data ./data
EXPOSE 8000
# Seed is idempotent, so it's safe to run on every start.
CMD ["sh", "-c", "python -m deal_finder.seed data/seed_listings.csv && uvicorn deal_finder.main:app --host 0.0.0.0 --port 8000"]
