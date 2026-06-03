-- ===========================================================================
-- setup.sql — bootstrap pg_duckdb against the MinIO (S3) lab and run the
--             first analytical query over a 1M-row Parquet file.
--
-- Run after `docker compose up -d`:
--     psql postgres://postgres:duckdb@localhost:5432/postgres -f setup.sql
--
-- NOTE ON VERSIONS: the secret-creation syntax changes occasionally across
-- pg_duckdb releases. We try the modern function; if your version rejects it,
-- use the INSERT-into-duckdb.secrets fallback shown (commented) below.
-- Check your version with:  SELECT * FROM pg_available_extensions WHERE name='pg_duckdb';
-- ===========================================================================

-- 1) Turn on the embedded DuckDB engine -------------------------------------
CREATE EXTENSION IF NOT EXISTS pg_duckdb;

-- 2) Register the MinIO bucket as an S3 secret -------------------------------
--    'minio:9000' is the in-Docker hostname; path-style + plain HTTP are the
--    two MinIO-specific settings that differ from real AWS S3.
SELECT duckdb.create_simple_secret(
    type      := 'S3',
    key_id    := 'minioadmin',
    secret    := 'minioadmin',
    endpoint  := 'minio:9000',
    use_ssl   := 'false',
    url_style := 'path'
);

-- --- Fallback for older pg_duckdb that lacks create_simple_secret: ----------
-- INSERT INTO duckdb.secrets (type, key_id, secret, endpoint, use_ssl)
-- VALUES ('S3', 'minioadmin', 'minioadmin', 'minio:9000', false);

-- 3) Smoke test: read 5 rows straight from the Parquet file in S3 ------------
SELECT * FROM read_parquet('s3://warehouse/sample_1m.parquet') LIMIT 5;

-- 4) The payoff: an OLAP aggregation over 1,000,000 rows of Parquet ----------
SELECT region,
       COUNT(*)               AS orders,
       ROUND(SUM(amount))     AS revenue,
       ROUND(AVG(amount), 2)  AS avg_order
FROM read_parquet('s3://warehouse/sample_1m.parquet')
GROUP BY region
ORDER BY revenue DESC;

-- 5) (Optional) prove it's DuckDB executing, not native Postgres ------------
-- EXPLAIN SELECT COUNT(*) FROM read_parquet('s3://warehouse/sample_1m.parquet');
--   -> look for a "Custom Scan (DuckDB)" node in the plan.

-- 6) (Optional) the killer move: join live PG data to the S3 lake -----------
-- CREATE TABLE customers (id BIGINT PRIMARY KEY, tier TEXT);
-- INSERT INTO customers
--   SELECT g, (ARRAY['free','pro','enterprise'])[1 + g % 3]
--   FROM generate_series(1, 50000) g;
--
-- SELECT c.tier, COUNT(*) AS orders, ROUND(SUM(o.amount)) AS revenue
-- FROM customers c
-- JOIN read_parquet('s3://warehouse/sample_1m.parquet') o
--   ON o.customer_id = c.id
-- GROUP BY c.tier
-- ORDER BY revenue DESC;
