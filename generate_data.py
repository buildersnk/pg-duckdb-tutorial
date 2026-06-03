"""
generate_data.py — synthesise a 1,000,000-row sales dataset and write it to Parquet.

We use DuckDB itself to build the data (on-theme, and very fast). The output lands
at data/sample_1m.parquet, which docker-compose then uploads into the MinIO
'warehouse' bucket automatically.

Run:
    uv run python generate_data.py
        (or)  pip install duckdb && python generate_data.py
"""

from pathlib import Path

import duckdb

OUT_DIR = Path(__file__).parent / "data"
OUT_FILE = OUT_DIR / "sample_1m.parquet"
N_ROWS = 1_000_000

# Schema we synthesise:
#   order_id      BIGINT      1..N
#   customer_id   BIGINT      1..50,000  (so it can JOIN a Postgres customers table)
#   region        VARCHAR     one of 6 regions
#   category      VARCHAR     one of 8 product categories
#   amount        DOUBLE      ~ lognormal-ish order value, 5..5000
#   quantity      INTEGER     1..20
#   order_ts      TIMESTAMP   spread across the last ~3 years
SQL = f"""
COPY (
    SELECT
        i AS order_id,
        (1 + (hash(i)        % 50000))::BIGINT                       AS customer_id,
        ['North America','Europe','APAC','LATAM','Middle East','Africa']
            [(1 + (hash(i * 7)  % 6))::BIGINT]                       AS region,
        ['Electronics','Apparel','Home','Grocery','Toys','Beauty','Sports','Books']
            [(1 + (hash(i * 13) % 8))::BIGINT]                       AS category,
        round(5 + (abs(hash(i * 17)) % 500000) / 100.0, 2)          AS amount,
        (1 + (hash(i * 23) % 20))::INTEGER                          AS quantity,
        TIMESTAMP '2023-01-01 00:00:00'
            + ((hash(i * 29) % 94608000) * INTERVAL '1 second')     AS order_ts
    FROM range(1, {N_ROWS} + 1) AS t(i)
) TO '{OUT_FILE.as_posix()}' (FORMAT parquet, COMPRESSION zstd);
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(SQL)

    rows, cols = con.execute(
        f"SELECT COUNT(*), COUNT(*) FILTER (WHERE TRUE) FROM read_parquet('{OUT_FILE.as_posix()}')"
    ).fetchone()
    size_mb = OUT_FILE.stat().st_size / 1_048_576

    print(f"✅ Wrote {rows:,} rows → {OUT_FILE}  ({size_mb:.1f} MB, zstd-compressed Parquet)")
    print("\nPreview:")
    con.sql(
        f"SELECT region, category, amount, quantity, order_ts "
        f"FROM read_parquet('{OUT_FILE.as_posix()}') LIMIT 5"
    ).show()
    print("Next:  docker compose up -d   then   psql ... -f setup.sql")


if __name__ == "__main__":
    main()
