# pg_duckdb Training Lab 🦆🐘

A first-principles, hands-on course for understanding **DuckDB**, **Postgres**, and
the **pg_duckdb** extension — with a real local lab: Postgres + an open-source S3
bucket (MinIO) + a 1-million-row Parquet file.

## What's in here

| File | Purpose |
|------|---------|
| `pg_duckdb_canvas.py` | The interactive Streamlit training canvas (tooltips + "5 Whys" on every concept). |
| `generate_data.py` | Uses DuckDB to synthesise a **1M-row** sales Parquet file → `data/sample_1m.parquet`. |
| `docker-compose.yml` | Spins up **pg_duckdb** + **MinIO** (S3) and auto-uploads the Parquet into a `warehouse` bucket. |
| `setup.sql` | `CREATE EXTENSION pg_duckdb`, registers the MinIO S3 secret, runs the first lake queries. |
| `Makefile` | One-command workflow (`make lab`, `make canvas`, ...). |

## Prerequisites

- **Docker** (with `docker compose`)
- **uv** (or Python 3.13+ with `pip`)
- `psql` client (for running `setup.sql` / interactive queries)

## Quick start

### A. The training canvas (concepts)
```bash
uv run streamlit run pg_duckdb_canvas.py
# or:  make canvas
```
Hover the **dotted blue terms** for tooltips; open the **5 Whys** drop-downs to drill
from symptom to root cause. Walk the sidebar top-to-bottom.

### B. The runnable lab (Postgres querying 1M rows of Parquet in S3)
```bash
make lab        # = generate data → docker up → wait for PG → run setup.sql
```
Or step by step:
```bash
uv run python generate_data.py     # 1) build data/sample_1m.parquet
docker compose up -d               # 2) pg_duckdb + MinIO + bucket upload
make setup                         # 3) extension + S3 secret + first query
make psql                          # 4) interactive SQL shell
```

- **MinIO console:** http://localhost:9001 (`minioadmin` / `minioadmin`)
- **Postgres:** `postgres://postgres:duckdb@localhost:5432/postgres`

### The payoff query
```sql
SELECT region,
       COUNT(*)            AS orders,
       ROUND(SUM(amount))  AS revenue,
       ROUND(AVG(amount))  AS avg_order
FROM read_parquet('s3://warehouse/sample_1m.parquet')
GROUP BY region
ORDER BY revenue DESC;
```
One Postgres connection, one SQL statement, a million rows of columnar Parquet scanned
from S3 — that's pg_duckdb.

## Tear down
```bash
make down     # stop containers
make clean    # stop + delete volumes AND generated data
```

## Notes & gotchas

- **MinIO ≠ AWS defaults.** You must set `url_style := 'path'` and `use_ssl := 'false'`
  for the local lab. Against real AWS S3 you'd drop both (virtual-host style + HTTPS).
- **Version drift.** The secret-creation syntax has changed across pg_duckdb releases.
  `setup.sql` uses `duckdb.create_simple_secret(...)` and includes a commented
  `INSERT INTO duckdb.secrets ...` fallback for older builds. Check yours with
  `SELECT * FROM pg_available_extensions WHERE name = 'pg_duckdb';`.
- **Which engine ran?** Prefix any query with `EXPLAIN` and look for a
  `Custom Scan (DuckDB)` node to confirm DuckDB (not native Postgres) executed it.
- **Architecture mismatch?** The `pgduckdb/pgduckdb:17-main` image is multi-arch and
  runs on Apple Silicon and x86. If you hit a pull issue, try `:16-main`.
