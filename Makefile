# pg_duckdb lab — one-command workflow.
# Requires: docker (with compose), and uv OR python+pip with duckdb installed.

PSQL_URL := postgres://postgres:duckdb@localhost:5432/postgres

.PHONY: help canvas data up down logs setup lab psql clean

help:
	@echo "Targets:"
	@echo "  make canvas   - run the Streamlit training canvas"
	@echo "  make data     - generate data/sample_1m.parquet (1M rows)"
	@echo "  make up       - docker compose up -d (pg_duckdb + MinIO + bucket)"
	@echo "  make setup    - run setup.sql against Postgres (extension+secret+query)"
	@echo "  make lab      - data -> up -> wait -> setup   (full bootstrap)"
	@echo "  make psql     - open an interactive psql shell"
	@echo "  make down     - stop the stack"
	@echo "  make clean    - stop the stack AND delete volumes + generated data"

canvas:
	uv run streamlit run pg_duckdb_canvas.py

data:
	uv run python generate_data.py

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

setup:
	@echo ">>> waiting for Postgres to accept connections..."
	@until docker exec pgduck_postgres pg_isready -U postgres >/dev/null 2>&1; do sleep 1; done
	psql "$(PSQL_URL)" -f setup.sql

lab: data up setup
	@echo "✅ Lab is ready. Try:  make psql"

psql:
	psql "$(PSQL_URL)"

clean:
	docker compose down -v
	rm -rf data
