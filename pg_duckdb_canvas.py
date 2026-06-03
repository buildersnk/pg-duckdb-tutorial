"""
pg_duckdb Interactive Training Canvas
=====================================

A first-principles, hands-on learning app that teaches you DuckDB, Postgres,
and the pg_duckdb extension — and how to spin up a local lab with an
open-source S3 bucket (MinIO) and a 1M-row Parquet file.

Run it:
    uv run streamlit run pg_duckdb_canvas.py
        (or)  streamlit run pg_duckdb_canvas.py

Every concept ships with:
  • a hover TOOLTIP (the dotted-underline terms) with a plain-language explainer
  • a "5 Whys" drill-down that takes you from symptom to root cause
"""

import streamlit as st

st.set_page_config(page_title="pg_duckdb Canvas", page_icon="🦆", layout="wide")

# --------------------------------------------------------------------------- #
#  STYLING + REUSABLE LEARNING COMPONENTS
# --------------------------------------------------------------------------- #
st.markdown(
    """
<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
<style>
    /* ---- Material Design theme (Materialize-inspired) ---------------------
       Palette:  primary  Indigo  #3F51B5 / dark #303F9F / light #C5CAE9
                 accent   Teal    #009688
                 duck     Amber   #FF8F00
                 pg       Indigo-blue #336791
                 surface  #FFFFFF on app bg #ECEFF1                          */

    html, body, [class*="css"], .stMarkdown, .stRadio, button, input, textarea {
        font-family: 'Roboto', 'Helvetica Neue', Arial, sans-serif !important;
    }
    .stApp { background-color: #ECEFF1; color: #263238; }
    .block-container { padding-top: 2.2rem; }

    /* Pin MAIN-area text dark so it stays readable even if the user's base
       Streamlit theme is dark (otherwise white text lands on white cards). */
    section.main p, section.main li, section.main span,
    section.main label, section.main td, section.main th,
    [data-testid="stAppViewContainer"] .stMarkdown p,
    [data-testid="stAppViewContainer"] .stMarkdown li {
        color: #263238;
    }
    /* Alerts (st.info/success/warning) — force readable dark text + light bg */
    section.main div[data-testid="stAlert"] { color: #1A2327; }
    section.main div[data-testid="stAlert"] * { color: #1A2327 !important; }

    /* ---- Typography ---- */
    .main-header {
        font-size: 2.3rem; font-weight: 500; color: #1A237E; letter-spacing: .2px;
        line-height: 1.2; margin-bottom: .35rem;
    }
    .main-header::after {
        content: ""; display: block; width: 56px; height: 4px; margin-top: 10px;
        background: linear-gradient(90deg, #3F51B5, #009688); border-radius: 2px;
    }
    .sub-header {
        font-size: 1.35rem; font-weight: 500; color: #37474F; margin: 1.1rem 0 .3rem;
    }
    .highlight { color: #FF6F00; font-weight: 700; }

    /* ---- Material cards (elevation) ---- */
    .card {
        background: #FFFFFF; padding: 20px 22px; border-radius: 8px; margin-bottom: 16px;
        border-top: 4px solid #3F51B5; color: #263238; line-height: 1.55rem;
        box-shadow: 0 2px 2px rgba(0,0,0,.10), 0 1px 5px rgba(0,0,0,.08);
        transition: box-shadow .2s ease, transform .2s ease;
    }
    .card:hover {
        box-shadow: 0 6px 12px rgba(0,0,0,.16), 0 3px 6px rgba(0,0,0,.12);
        transform: translateY(-1px);
    }
    .card strong { color: #1A237E; }
    .card-duck { border-top-color: #FF8F00; }
    .card-duck strong { color: #E65100; }
    .card-pg   { border-top-color: #336791; }
    .card-pg strong { color: #1A3A5A; }

    /* ---- Buttons: Material raised ---- */
    .stButton > button {
        background: #3F51B5; color: #FFFFFF; border: none; border-radius: 4px;
        padding: .55rem 1.4rem; font-weight: 500; text-transform: uppercase;
        letter-spacing: .6px; font-size: .85rem;
        box-shadow: 0 2px 2px rgba(0,0,0,.14), 0 1px 5px rgba(0,0,0,.12);
        transition: background .2s, box-shadow .2s;
    }
    .stButton > button:hover {
        background: #303F9F; color: #FFFFFF;
        box-shadow: 0 4px 8px rgba(0,0,0,.20), 0 2px 4px rgba(0,0,0,.16);
    }
    .stButton > button:focus { color: #FFFFFF; box-shadow: 0 0 0 3px #C5CAE9; }

    /* ---- Radio groups as material surfaces ---- */
    div[role="radiogroup"] {
        background: #FFFFFF; border-radius: 8px; padding: 10px 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,.12); margin-bottom: .4rem;
    }
    div[role="radiogroup"] label { padding: 3px 0; }

    /* ---- Expanders (5 Whys) as elevated panels ---- */
    div[data-testid="stExpander"] {
        border: none !important; border-radius: 8px; overflow: hidden;
        box-shadow: 0 1px 3px rgba(0,0,0,.12); margin-bottom: 12px; background: #FFFFFF;
    }
    div[data-testid="stExpander"] summary { font-weight: 500; color: #303F9F; }
    div[data-testid="stExpander"] summary:hover { background: #F5F6FA; }

    /* ---- Sidebar as an app bar ---- */
    section[data-testid="stSidebar"] {
        background: #1A237E;
        box-shadow: 2px 0 6px rgba(0,0,0,.25);
    }
    section[data-testid="stSidebar"] * { color: #E8EAF6 !important; }
    section[data-testid="stSidebar"] .stRadio > div { background: transparent; box-shadow: none; }
    /* sidebar info box: dark translucent surface so the light text reads */
    section[data-testid="stSidebar"] div[data-testid="stAlert"] {
        background: rgba(255,255,255,.10); border-radius: 8px;
    }

    /* ---- Code blocks ---- */
    .stCodeBlock, pre { border-radius: 8px !important;
        box-shadow: 0 1px 3px rgba(0,0,0,.18) !important; }

    /* ---- Inline hover tooltip (Material dark) ---- */
    .tt { position: relative; cursor: help; color: #00695C; font-weight: 500;
          border-bottom: 2px dotted #009688; }
    .tt .ttbox {
        visibility: hidden; opacity: 0; transition: opacity .18s ease-in-out;
        width: 330px; background: #263238; color: #ECEFF1; text-align: left;
        border-radius: 6px; padding: 12px 14px; position: absolute; z-index: 99;
        bottom: 140%; left: 50%; margin-left: -165px; font-weight: 400;
        font-size: .85rem; line-height: 1.4rem;
        box-shadow: 0 8px 16px rgba(0,0,0,.30), 0 3px 6px rgba(0,0,0,.22);
    }
    .tt .ttbox::after {
        content: ""; position: absolute; top: 100%; left: 50%; margin-left: -6px;
        border-width: 6px; border-style: solid;
        border-color: #263238 transparent transparent transparent;
    }
    .tt:hover .ttbox { visibility: visible; opacity: 1; }
</style>
""",
    unsafe_allow_html=True,
)


def tip(term: str, explainer: str) -> str:
    """Return an inline HTML span with a dotted underline + hover tooltip."""
    safe = explainer.replace('"', "&quot;")
    return f'<span class="tt">{term}<span class="ttbox">{safe}</span></span>'


def why5(term: str, whys: list[tuple[str, str]], icon: str = "🤔") -> None:
    """Render a '5 Whys' root-cause drill-down inside an expander."""
    with st.expander(f"{icon}  5 Whys → {term}"):
        st.caption(
            "The '5 Whys' is a root-cause technique: keep asking *why* until you hit "
            "the bedrock reason, not just the surface symptom."
        )
        for i, (q, a) in enumerate(whys, 1):
            st.markdown(f"**Why #{i} — {q}**")
            st.markdown(f"> {a}")


def md(text: str) -> None:
    """Markdown that allows our inline tooltip HTML."""
    st.markdown(text, unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  SESSION STATE
# --------------------------------------------------------------------------- #
st.session_state.setdefault("quiz_score", 0)
st.session_state.setdefault("quiz_submitted", False)

# --------------------------------------------------------------------------- #
#  SIDEBAR NAV
# --------------------------------------------------------------------------- #
st.sidebar.title("🦆🐘 pg_duckdb Canvas")
st.sidebar.caption("From first principles to a running lab.")
PAGES = [
    "🏠 Home — Why this exists",
    "🧱 OLTP vs OLAP (the root)",
    "🦆 What is DuckDB",
    "🐘 What is Postgres",
    "💍 What is pg_duckdb",
    "🪣 Lab: Docker + S3 + 1M Parquet",
    "⌨️ SQL Playground (walkthrough)",
    "💼 Business Use Cases",
    "🧠 Knowledge Quiz",
]
page = st.sidebar.radio("Navigate the curriculum:", PAGES)
st.sidebar.divider()
st.sidebar.info(
    "💡 **How to learn here:** hover the **dotted blue terms** for tooltips, "
    "and open the **5 Whys** drop-downs to drill from symptom to root cause."
)

# =========================================================================== #
#  PAGE: HOME
# =========================================================================== #
if page == PAGES[0]:
    md("<div class='main-header'>Understanding pg_duckdb from First Principles</div>")
    md(
        "This canvas takes you from the **physics of databases** all the way to a "
        "**running lab** on your laptop: a Postgres that can query a 1-million-row "
        "Parquet file sitting in an open-source S3 bucket — in milliseconds."
    )

    md(
        "<div class='card'>"
        "<strong>The one-sentence definition</strong><br><br>"
        + tip(
            "pg_duckdb",
            "An official open-source Postgres extension (built with Hydra + DuckDB Labs / "
            "MotherDuck) that embeds the DuckDB analytics engine *inside* Postgres, so a single "
            "Postgres connection can run fast analytical queries — including directly over "
            "Parquet/CSV files in S3 — without a separate data warehouse.",
        )
        + " embeds the "
        + tip(
            "DuckDB",
            "An in-process columnar OLAP database — 'SQLite for analytics'. No server to "
            "run; it executes inside your application process and is built to scan and "
            "aggregate large columnar datasets very fast.",
        )
        + " analytics engine inside "
        + tip(
            "Postgres",
            "The world's most popular open-source relational database. It is a row-store "
            "tuned for OLTP: many small reads/writes of individual records (orders, users, "
            "payments) with strong transactional guarantees.",
        )
        + ", so one database speaks both <span class='highlight'>OLTP</span> (transactions) "
        "and <span class='highlight'>OLAP</span> (analytics)."
        "</div>"
    )

    md("<div class='sub-header'>What you'll be able to do by the end</div>")
    st.markdown(
        """
- Explain **why** OLTP and OLAP engines are built differently (row vs column storage).
- Describe what DuckDB, Postgres, and pg_duckdb each are — and where the boundaries lie.
- **Spin up the whole lab with one command**: pg_duckdb + MinIO (S3) + a 1M-row Parquet file.
- Run real queries that read Parquet *straight from S3* through a normal `psql` connection.
- Recognise the **business use cases** where this pattern saves real money and time.
        """
    )

    why5(
        "Why does pg_duckdb need to exist at all?",
        [
            ("Why can't Postgres just do analytics itself?",
             "It can, but slowly. Postgres stores data **row-by-row**, so a query like "
             "`SUM(revenue)` over 50M rows must read every column of every row off disk."),
            ("Why is reading every column so expensive?",
             "Analytics usually touches 2–3 columns out of 50. A row-store can't skip the "
             "unused columns — they're physically interleaved on the same disk pages."),
            ("Why not just add a data warehouse (Snowflake/BigQuery)?",
             "That works but adds a **second system**: more cost, more ETL pipelines, data "
             "copies, sync lag, and a second SQL dialect for your team to learn."),
            ("Why is a second system such a burden?",
             "Every copy of data drifts, every pipeline breaks, and 'is the warehouse fresh?' "
             "becomes a daily question. Complexity compounds operationally."),
            ("So why pg_duckdb?",
             "**Root cause:** teams want analytical speed *without* a second system. pg_duckdb "
             "puts a columnar OLAP engine inside the Postgres they already run, querying live "
             "tables AND S3 files from one connection."),
        ],
    )

# =========================================================================== #
#  PAGE: OLTP vs OLAP
# =========================================================================== #
elif page == PAGES[1]:
    md("<div class='main-header'>OLTP vs OLAP — the fork that explains everything</div>")
    md(
        "Almost every design decision in this whole topic traces back to one split. "
        "Master this and the rest is downhill."
    )

    col1, col2 = st.columns(2)
    with col1:
        md(
            "<div class='card card-pg'>"
            "<strong>🐘 OLTP — Online Transaction Processing</strong><br><br>"
            "The "
            + tip("row-store", "Data for one record is stored together on disk. Great when you "
                  "fetch or modify whole records (one order, one user) at a time.")
            + " world. Think: 'insert this order', 'update this balance', 'fetch user 42'.<br><br>"
            "• Many tiny reads/writes<br>"
            "• Touches <strong>few rows, all columns</strong><br>"
            "• Needs ACID transactions<br>"
            "• Postgres / MySQL / Oracle"
            "</div>"
        )
    with col2:
        md(
            "<div class='card card-duck'>"
            "<strong>🦆 OLAP — Online Analytical Processing</strong><br><br>"
            "The "
            + tip("columnar / column-store", "Each column is stored together on disk. A query "
                  "reading 3 of 50 columns only touches those 3 — and compresses them tightly "
                  "because neighbouring values are similar.")
            + " world. Think: 'average revenue per region last quarter'.<br><br>"
            "• Few huge scanning queries<br>"
            "• Touches <strong>many rows, few columns</strong><br>"
            "• Needs raw scan/aggregate speed<br>"
            "• DuckDB / Snowflake / ClickHouse"
            "</div>"
        )

    md("<div class='sub-header'>The physical reason: how bytes sit on disk</div>")
    st.code(
        """ROW-STORE (OLTP / Postgres)         COLUMN-STORE (OLAP / DuckDB)
-----------------------------       ------------------------------
[id=1, name=A, revenue=100]         id:      [1, 2, 3, ...]
[id=2, name=B, revenue=250]         name:    [A, B, C, ...]
[id=3, name=C, revenue=90 ]         revenue: [100, 250, 90, ...]

SUM(revenue) must read EVERY        SUM(revenue) reads ONLY the
field of EVERY row.                 revenue column. 10-100x less I/O.""",
        language="text",
    )

    md(
        "This is why "
        + tip("vectorized execution", "Processing data in batches of thousands of values per "
              "CPU instruction (SIMD) instead of one row at a time. Column-stores can do this "
              "because a column is already a tight contiguous array.")
        + " makes DuckDB so fast at aggregation, and why "
        + tip("Parquet", "An open columnar file format. It stores data by column with "
              "compression + per-chunk min/max statistics, so engines can skip whole sections "
              "of a file. It is essentially 'columnar storage as a file' — DuckDB's natural prey.")
        + " is the perfect on-disk file format for analytics."
    )

    why5(
        "Why can't one storage layout serve both workloads perfectly?",
        [
            ("Why does OLTP prefer rows?",
             "It fetches/edits whole records. Keeping a record's fields together = one disk seek."),
            ("Why does OLAP prefer columns?",
             "It scans 2-3 columns across millions of rows. Storing each column contiguously = "
             "read only what you need, and compress it hard."),
            ("Why can't you just store both layouts?",
             "You can — but you now keep two copies in sync on every write, doubling storage and "
             "write cost. That trade-off is exactly what 'HTAP' systems wrestle with."),
            ("Why does keeping two copies in sync hurt?",
             "Writes must update both; readers must agree on which is fresh. Consistency + cost "
             "rise fast."),
            ("So what's the pragmatic answer?",
             "**Root cause:** use a row-store for live transactional data, and bolt on a columnar "
             "*engine* (DuckDB) that can read columnar *files* (Parquet) on demand. That's the "
             "pg_duckdb bet: don't duplicate storage, attach a second engine."),
        ],
    )

# =========================================================================== #
#  PAGE: DUCKDB
# =========================================================================== #
elif page == PAGES[2]:
    md("<div class='main-header'>🦆 DuckDB — 'SQLite for analytics'</div>")
    md(
        "DuckDB is an "
        + tip("in-process", "It runs *inside* your program's process — no server, no network "
              "hop, no port to manage. You `import duckdb` and it's just there, like SQLite.")
        + " columnar OLAP database. There is no server to start; it executes inside whatever "
        "process loads it (Python, a CLI, or — crucially — Postgres)."
    )

    md("<div class='sub-header'>Why people fall in love with it</div>")
    st.markdown(
        """
1. **Zero setup** — a single binary / library, no daemon.
2. **Blazing aggregation** — vectorized, columnar, multi-core by default.
3. **Reads files in place** — query `*.parquet`, `*.csv`, `*.json`, even straight from S3,
   *without loading them into a database first*.
4. **Full SQL** — window functions, CTEs, joins, the works.
        """
    )

    st.code(
        """-- DuckDB querying a Parquet file in S3 directly. No table, no import.
SELECT region, SUM(amount) AS revenue
FROM 's3://warehouse/sample_1m.parquet'
GROUP BY region
ORDER BY revenue DESC;""",
        language="sql",
    )

    md(
        "That ability to treat "
        + tip("S3 object storage", "Cheap, infinite, HTTP-accessed file storage (AWS S3, or "
              "open-source MinIO/Ceph). You pay pennies per GB and it's the de-facto home of "
              "'data lake' files. DuckDB reads it over HTTP via its httpfs extension.")
        + " as if it were a SQL table is the single most important DuckDB superpower for our lab."
    )

    md("<div class='sub-header'>What DuckDB is NOT good at</div>")
    md(
        "<div class='card'>"
        "❌ High-concurrency tiny writes (it's not built for thousands of users inserting orders).<br>"
        "❌ Being a shared multi-user server-of-record.<br>"
        "❌ Long-lived transactions across many clients.<br><br>"
        "👉 Which is <em>exactly</em> what Postgres is great at. Hence the marriage."
        "</div>"
    )

    why5(
        "Why is DuckDB so much faster than Postgres at a GROUP BY over 1M rows?",
        [
            ("Why does it read less data?",
             "Columnar storage + Parquet let it read only the referenced columns, skipping the rest."),
            ("Why does it process rows faster once read?",
             "Vectorized execution runs one CPU operation over thousands of values at once (SIMD), "
             "instead of a function call per row."),
            ("Why doesn't Postgres do that?",
             "Postgres' executor is row-at-a-time (tuple-by-tuple) and its heap is row-oriented — "
             "great for OLTP, poor for wide scans."),
            ("Why was Postgres built row-at-a-time?",
             "Its core job is transactional correctness for many concurrent small operations, "
             "where per-row overhead is negligible and ACID matters most."),
            ("So what's the real lesson?",
             "**Root cause:** speed differences come from *architecture matched to workload*, not "
             "from one engine being 'better'. pg_duckdb lets you pick the right engine per query."),
        ],
        icon="⚡",
    )

# =========================================================================== #
#  PAGE: POSTGRES
# =========================================================================== #
elif page == PAGES[3]:
    md("<div class='main-header'>🐘 Postgres — the transactional workhorse</div>")
    md(
        "Postgres is the open-source relational database that runs a huge share of the world's "
        "applications. Its job is to be the reliable "
        + tip("system of record", "The authoritative, always-correct store of your business "
              "truth: orders, payments, accounts. If these are wrong, the business is wrong.")
        + " for live operational data."
    )

    md("<div class='sub-header'>Why Postgres is the perfect host for DuckDB</div>")
    st.markdown(
        """
- **Extensibility is in its DNA.** Postgres has a first-class
  [extension](https://www.postgresql.org/docs/current/extend.html) system (PostGIS, pgvector, …).
  pg_duckdb is just another extension.
- **It owns the client relationship.** Apps, BI tools, and `psql` already speak the
  Postgres wire protocol. Embedding DuckDB means *they don't have to change anything*.
- **It has the live data.** Your fresh transactional tables are already here — no export needed.
        """
    )

    md(
        "An "
        + tip("extension", "A package you `CREATE EXTENSION` to add new functions, types, or "
              "even whole execution engines to Postgres, without forking it. pg_duckdb is loaded "
              "via shared_preload_libraries and hooks into the planner so qualifying queries are "
              "routed to DuckDB.")
        + " can hook deep into the query planner — which is precisely how pg_duckdb hands "
        "analytical queries to DuckDB while leaving transactional ones to native Postgres. "
        "And if DuckDB hits something it can't handle, it "
        + tip("falls back", "If the embedded DuckDB engine meets an unsupported data type, "
              "function, or configuration, pg_duckdb transparently hands the query back to the "
              "native Postgres executor instead of erroring out.")
        + " to native Postgres automatically."
    )

    md(
        "<div class='card card-pg'>"
        "<strong>Mental model</strong><br><br>"
        "Postgres is the <em>front door, the security guard, and the filing cabinet of truth</em>. "
        "DuckDB, via pg_duckdb, is the <em>number-crunching analyst</em> Postgres calls into the "
        "room when a heavy analytical question shows up."
        "</div>"
    )

    why5(
        "Why embed the analytics engine in Postgres instead of the other way around?",
        [
            ("Why not make DuckDB the front door?",
             "DuckDB isn't built for many concurrent client connections or as a multi-user "
             "system-of-record; Postgres is."),
            ("Why does the front door matter so much?",
             "Whoever owns the connection owns compatibility with every existing app, driver, "
             "and BI tool. Postgres already has that ecosystem."),
            ("Why is reusing the ecosystem valuable?",
             "Zero client changes = instant adoption. Your dashboard tool just connects to "
             "Postgres as always and suddenly scans Parquet at OLAP speed."),
            ("Why is zero-client-change the deciding factor?",
             "Migration cost is what kills most 'better' databases. Removing it removes the "
             "main barrier to adoption."),
            ("Root cause?",
             "**Root cause:** the scarce resource is *adoption*, not raw speed. Hosting DuckDB "
             "inside Postgres maximises adoption by changing nothing for the user."),
        ],
        icon="🏠",
    )

# =========================================================================== #
#  PAGE: PG_DUCKDB
# =========================================================================== #
elif page == PAGES[4]:
    md("<div class='main-header'>💍 pg_duckdb — the marriage</div>")
    md(
        "pg_duckdb is a Postgres extension that embeds DuckDB. With it, one Postgres "
        "connection can: query normal Postgres tables (OLTP), run DuckDB-accelerated "
        "analytics over those tables, **and** read/write Parquet & CSV directly in S3."
    )

    md("<div class='sub-header'>The three things it gives you</div>")
    c1, c2, c3 = st.columns(3)
    with c1:
        md("<div class='card card-duck'><strong>1. Faster analytics on PG data</strong><br><br>"
           "Heavy aggregations over your Postgres tables get routed to DuckDB's vectorized engine. "
           "Force it with " + tip("SET duckdb.force_execution = true",
           "By default DuckDB only kicks in when it sees a DuckDB-specific function like "
           "read_parquet(). This switch forces the vectorized engine even for queries that only "
           "touch plain Postgres tables.") + ".</div>")
    with c2:
        md("<div class='card card-duck'><strong>2. Query the data lake</strong><br><br>"
           + tip("read_parquet()", "A DuckDB table-function exposed through pg_duckdb. You pass "
                 "it an S3 path or glob (s3://bucket/*.parquet) and it streams the file as if it "
                 "were a SQL table — no import step. read_csv() / read_json() exist too.")
           + " lets you `SELECT` from S3 Parquet/CSV/JSON files straight from psql.</div>")
    with c3:
        md("<div class='card card-duck'><strong>3. One SQL, one connection</strong><br><br>"
           "Join a live Postgres `orders` table against a 1M-row Parquet file in S3 in a single query.</div>")

    md("<div class='sub-header'>How it actually works under the hood</div>")
    st.code(
        """  Your app / psql
        │   (standard Postgres wire protocol — unchanged)
        ▼
  ┌─────────────────────────────────────────────┐
  │   PostgreSQL server                          │
  │                                              │
  │   Query planner ── is this analytical? ──┐   │
  │        │ no                          yes  │   │
  │        ▼                                  ▼   │
  │   Native PG executor          pg_duckdb → DuckDB engine
  │   (row store, ACID)           (vectorized, columnar)
  │        ▲   unsupported? fall back │          │
  │        └──────────────────────────┘          │
  └──────────────────────────────────┼───────────┘
                                     │ httpfs
                                     ▼
                         S3 / MinIO  (Parquet, CSV, JSON)""",
        language="text",
    )

    md(
        "The magic verb is "
        + tip("CREATE EXTENSION pg_duckdb", "Loads the extension into a database. After this, "
              "DuckDB lives inside the Postgres process and new functions like read_parquet() "
              "and the duckdb.* schema become available.")
        + ". After that, you point it at S3 by storing a "
        + tip("secret", "Credentials (key, secret, endpoint) telling the embedded DuckDB how to "
              "reach your S3/MinIO bucket. In pg_duckdb these live in the duckdb.secrets table "
              "or are created via duckdb.create_simple_secret(...).")
        + " for your bucket, and you're querying the data lake."
    )

    st.warning(
        "⚠️ **Honesty note:** exact secret/setup SQL varies a little across pg_duckdb versions. "
        "The Lab page gives you copy-paste commands plus a fallback, and tells you how to check "
        "your version. The *concepts* above are stable; the *syntax* occasionally moves."
    )

    why5(
        "Why is 'join a live table to an S3 Parquet file in one query' such a big deal?",
        [
            ("Why would I want that?",
             "Operational data (today's orders) lives in Postgres; historical data (5 years of "
             "orders) is cheap to keep as Parquet in S3. Business questions span both."),
            ("Why not keep all history in Postgres too?",
             "Storing years of rarely-changed history in an OLTP row-store is expensive and "
             "bloats backups, vacuum, and indexes."),
            ("Why not move it all to a warehouse instead?",
             "Then you maintain a second system + ETL pipelines + a copy of the live data that "
             "lags reality."),
            ("Why does the lag matter?",
             "Most 'why is this dashboard wrong?' incidents are really 'the copy is stale'. "
             "Fewer copies = fewer such incidents."),
            ("Root cause?",
             "**Root cause:** pg_duckdb removes the copy. Hot data stays in PG, cold data stays "
             "cheap in S3, and one engine joins them live — fewer systems, no stale copy."),
        ],
        icon="💍",
    )

# =========================================================================== #
#  PAGE: LAB
# =========================================================================== #
elif page == PAGES[5]:
    md("<div class='main-header'>🪣 The Lab — Docker + S3 + a 1M-row Parquet file</div>")
    md(
        "Everything below ships as real files next to this app. The goal: from a cold "
        "laptop to *querying a million rows of Parquet in S3 through Postgres* in ~3 commands."
    )

    md("<div class='sub-header'>What spins up</div>")
    md(
        "<div class='card'>"
        "🐘 <strong>pg_duckdb</strong> — Postgres with the DuckDB extension preinstalled "
        "(image <code>pgduckdb/pgduckdb</code>).<br>"
        "🪣 <strong>" + tip("MinIO", "A fully open-source, S3-API-compatible object store you run "
        "in Docker. Anything that talks to AWS S3 talks to MinIO by just changing the endpoint URL. "
        "Perfect for a local 'S3 bucket' with no cloud account.") + "</strong> — your local S3 "
        "bucket + web console at <code>http://localhost:9001</code>.<br>"
        "📦 <strong>createbucket</strong> — a tiny init container that makes the bucket and "
        "uploads your Parquet file automatically."
        "</div>"
    )

    st.markdown("### Step 1 — generate the 1M-row Parquet file")
    st.caption("Uses DuckDB itself to synthesise realistic sales data — fast and dependency-light.")
    st.code("uv run python generate_data.py     # writes data/sample_1m.parquet", language="bash")

    st.markdown("### Step 2 — bring up the whole stack")
    st.code("docker compose up -d                # pg_duckdb + MinIO + auto bucket upload", language="bash")
    md(
        "MinIO console: " + tip("http://localhost:9001", "Log in with minioadmin / minioadmin. "
        "You'll see the 'warehouse' bucket and your sample_1m.parquet object sitting in it.")
        + "  ·  Postgres: <code>localhost:5432</code> (user <code>postgres</code> / pass <code>duckdb</code>)."
    )

    st.markdown("### Step 3 — connect and run the bootstrap SQL")
    st.code(
        "psql postgres://postgres:duckdb@localhost:5432/postgres -f setup.sql",
        language="bash",
    )
    md(
        "`setup.sql` does three things: "
        + tip("CREATE EXTENSION", "Turns on pg_duckdb in this database.")
        + ", registers the MinIO "
        + tip("S3 secret", "Tells embedded DuckDB the endpoint (minio:9000), keys, path-style "
              "URLs, and use_ssl=false so it can reach your local bucket.")
        + ", then runs your first analytical query over the Parquet file."
    )

    st.markdown("### The payoff query")
    st.code(
        """-- One Postgres connection, querying a million rows of Parquet in S3:
SELECT region,
       COUNT(*)            AS orders,
       ROUND(SUM(amount))  AS revenue,
       ROUND(AVG(amount))  AS avg_order
FROM read_parquet('s3://warehouse/sample_1m.parquet')
GROUP BY region
ORDER BY revenue DESC;""",
        language="sql",
    )

    md("<div class='sub-header'>The all-in-one shortcut</div>")
    st.code("make lab      # generate data → docker up → wait → run setup.sql", language="bash")
    st.success(
        "✅ If you get a region/revenue table back, congratulations — you just ran an "
        "OLAP query over an S3 data lake through an OLTP database. That's pg_duckdb."
    )

    why5(
        "Why use MinIO instead of just a local folder of Parquet files?",
        [
            ("Why not point read_parquet at a local path?",
             "You can for a toy — but real data lakes live in S3-style object storage, not local disk."),
            ("Why does object storage win for data lakes?",
             "It's cheap, effectively infinite, decoupled from compute, and accessed over a "
             "standard HTTP API many engines share."),
            ("Why does MinIO matter for *learning*?",
             "It speaks the exact S3 API, so the secret + s3:// paths you learn locally are the "
             "*same* ones you'll use against real AWS S3 — only the endpoint changes."),
            ("Why does 'only the endpoint changes' matter?",
             "Your lab skills transfer to production verbatim. No conceptual gap between toy and real."),
            ("Root cause?",
             "**Root cause:** training should mirror production's *interface*. MinIO gives you the "
             "real S3 interface for free, locally, so nothing you learn is throwaway."),
        ],
        icon="🪣",
    )

# =========================================================================== #
#  PAGE: SQL PLAYGROUND
# =========================================================================== #
elif page == PAGES[6]:
    md("<div class='main-header'>⌨️ SQL Walkthrough — every command, explained</div>")
    md("Copy these into `psql` after the lab is up. Each block has a tooltip on the key idea.")

    st.markdown("#### 1. Turn on the engine")
    st.code("CREATE EXTENSION IF NOT EXISTS pg_duckdb;", language="sql")
    md("Loads DuckDB into Postgres and exposes the " + tip("duckdb.* schema",
       "A namespace of helper functions/tables pg_duckdb adds, e.g. duckdb.secrets, "
       "duckdb.create_simple_secret(), duckdb.raw_query(), duckdb.query().") + ".")

    st.markdown("#### 2. Tell DuckDB how to reach MinIO")
    st.code(
        """-- Preferred (recent pg_duckdb):
SELECT duckdb.create_simple_secret(
    type      := 'S3',
    key_id    := 'minioadmin',
    secret    := 'minioadmin',
    endpoint  := 'minio:9000',
    use_ssl   := 'false',
    url_style := 'path'
);

-- Fallback (older versions): insert into the secrets table directly
INSERT INTO duckdb.secrets (type, key_id, secret, endpoint, use_ssl)
VALUES ('S3', 'minioadmin', 'minioadmin', 'minio:9000', false);""",
        language="sql",
    )
    md(
        tip("url_style := 'path'", "MinIO uses *path-style* URLs (minio:9000/bucket/key) rather "
            "than AWS's *virtual-host* style (bucket.s3.amazonaws.com/key). Setting this wrong is "
            "the #1 cause of 'cannot reach bucket' errors against MinIO.")
        + " and " + tip("use_ssl := 'false'", "MinIO in the lab runs plain HTTP. Real AWS S3 is "
          "HTTPS, so you'd flip this to true (the default) in production.")
        + " are the two MinIO-specific gotchas."
    )

    st.markdown("#### 3. Query the data lake")
    st.code(
        """SELECT * FROM read_parquet('s3://warehouse/sample_1m.parquet') LIMIT 5;

SELECT region, SUM(amount) AS revenue
FROM read_parquet('s3://warehouse/sample_1m.parquet')
GROUP BY region ORDER BY revenue DESC;""",
        language="sql",
    )
    md("Globs work too: " + tip("'s3://warehouse/year=*/*.parquet'",
       "A glob pattern reads many files as one logical table — the basis of partitioned data "
       "lakes, where files are split into folders like year=2024/month=01/ for fast pruning.")
       + " reads a whole partitioned folder as one table.")

    st.markdown("#### 4. The killer move: join live PG data to S3 Parquet")
    st.code(
        """-- customers lives in Postgres (OLTP); orders history lives in S3 (OLAP).
SELECT c.tier, COUNT(*) AS orders, SUM(o.amount) AS revenue
FROM customers c
JOIN read_parquet('s3://warehouse/sample_1m.parquet') o
  ON o.customer_id = c.id
GROUP BY c.tier
ORDER BY revenue DESC;""",
        language="sql",
    )
    md(
        "<div class='card'>This single query is the whole thesis: <strong>hot transactional data "
        "and cold lake data, joined live, through one connection, no ETL.</strong></div>"
    )

    st.markdown("#### 5. Write results back to the lake")
    st.code(
        """COPY (
    SELECT region, date_trunc('month', order_ts) AS mth, SUM(amount) AS revenue
    FROM read_parquet('s3://warehouse/sample_1m.parquet')
    GROUP BY 1, 2
) TO 's3://warehouse/agg/monthly_revenue.parquet' (FORMAT parquet);""",
        language="sql",
    )
    md("pg_duckdb can also " + tip("write Parquet to S3",
       "COPY (query) TO 's3://...' (FORMAT parquet) streams results back out as a new Parquet "
       "object — handy for building cheap pre-aggregated 'gold' tables in the lake.")
       + " — turning Postgres into a lightweight lake transformation engine.")

    st.info("🧪 Tip: prefix any statement with `EXPLAIN` to confirm whether DuckDB or native "
            "Postgres is executing it — you'll see a `Custom Scan (DuckDB)` node when it's routed.")

# =========================================================================== #
#  PAGE: BUSINESS USE CASES
# =========================================================================== #
elif page == PAGES[7]:
    md("<div class='main-header'>💼 Where this pays for itself</div>")
    md("Patterns to *recognise in the wild* — each is a place pg_duckdb removes a whole system.")

    cases = [
        ("📊 In-app analytics dashboards",
         "Your SaaS shows customers charts over their own data. Instead of a separate warehouse, "
         "pg_duckdb runs the heavy GROUP BYs inside the Postgres you already operate.",
         "Kill the warehouse + sync pipeline for customer-facing analytics."),
        ("🧊 Cheap historical archive",
         "Move 2+ year-old rows out of pricey Postgres storage into Parquet on S3, but still "
         "query them on demand via read_parquet — and join them to live data when needed.",
         "Shrink the OLTP database; keep cold data queryable at S3 prices."),
        ("🔎 Ad-hoc data-lake exploration",
         "Analysts point psql/BI tools at s3://lake/*.parquet without standing up Spark or a "
         "warehouse cluster for exploratory questions.",
         "Replace a Spark/warehouse cluster for interactive lake queries."),
        ("🏗️ Lightweight ELT / pre-aggregation",
         "Use COPY (...) TO 's3://.../gold.parquet' to build pre-aggregated 'gold' files on a "
         "schedule, straight from Postgres — no Airflow+Spark stack for simple rollups.",
         "Do small/medium transformations without a separate compute engine."),
        ("🧮 Federated reporting",
         "One report joining today's live orders (PG) with years of history (S3) in a single "
         "query — no nightly export of operational data into a warehouse.",
         "Eliminate the operational→warehouse copy for blended reports."),
    ]
    for title, body, payoff in cases:
        with st.expander(title):
            st.write(body)
            st.success(f"**The system it removes:** {payoff}")

    md("<div class='sub-header'>How to spot a fit (a checklist)</div>")
    st.markdown(
        """
- ✅ You already run Postgres and trust it.
- ✅ Your analytics are **read-heavy scans/aggregations**, not high-write OLTP.
- ✅ A lot of your data is **cold / historical** and would be cheaper as Parquet in S3.
- ✅ You feel the pain of a **second system** (warehouse + ETL + a stale copy).
- ⚠️ *Not* a fit if you need massive concurrent OLAP across a 200-person analytics org —
  that's still warehouse territory. pg_duckdb shines for **embedded + small/mid analytics.**
        """
    )

    why5(
        "Why does removing a system matter more than raw query speed?",
        [
            ("Why not just optimise the warehouse we have?",
             "Optimising still leaves you operating, paying for, and syncing two systems."),
            ("Why is operating two systems the real cost?",
             "Engineering time goes to pipelines, monitoring, access control, and reconciling "
             "copies — not to product."),
            ("Why does that engineering time dominate?",
             "Hardware is cheap; senior engineering attention is the true scarce resource."),
            ("Why does scarce attention decide architecture?",
             "Whatever consumes the most attention quietly becomes your biggest cost and risk."),
            ("Root cause?",
             "**Root cause:** the win isn't milliseconds, it's *deleting an entire operational "
             "surface*. Fewer systems → less attention spent → more shipped. Speed is the bonus."),
        ],
        icon="💸",
    )

# =========================================================================== #
#  PAGE: QUIZ
# =========================================================================== #
elif page == PAGES[8]:
    md("<div class='main-header'>🧠 Knowledge Quiz</div>")
    st.write("Five questions spanning first principles → the lab. Answers explained on submit.")

    q1 = st.radio(
        "1. Why is DuckDB faster than native Postgres at `SUM(amount)` over 1M rows?",
        ["A) It uses more indexes",
         "B) Columnar storage + vectorized execution read only the needed column, in batches",
         "C) It caches the whole table in RAM and Postgres can't"],
        help="Think about how bytes sit on disk and how the CPU processes them.",
    )
    q2 = st.radio(
        "2. What does pg_duckdb fundamentally do?",
        ["A) Replaces Postgres with DuckDB",
         "B) Embeds the DuckDB OLAP engine inside Postgres as an extension",
         "C) Exports Postgres tables to Snowflake"],
        help="It's an extension, not a replacement.",
    )
    q3 = st.radio(
        "3. In the lab, what role does MinIO play?",
        ["A) A faster version of Postgres",
         "B) An open-source, S3-API-compatible object store standing in for AWS S3",
         "C) A Python data-generation library"],
        help="Same API as AWS S3; only the endpoint changes.",
    )
    q4 = st.radio(
        "4. Why set `url_style := 'path'` and `use_ssl := 'false'` for MinIO?",
        ["A) To make queries run faster",
         "B) MinIO uses path-style URLs and (in the lab) plain HTTP, unlike AWS defaults",
         "C) They enable columnar storage"],
        help="These are the two classic MinIO-vs-AWS connection gotchas.",
    )
    q5 = st.radio(
        "5. What's the deepest business reason to adopt pg_duckdb?",
        ["A) It has the fastest single query benchmark",
         "B) It deletes an entire system (warehouse + ETL + stale copy) you'd otherwise operate",
         "C) It is the only way to read Parquet files"],
        help="Recall the 5-Whys root cause from the Use Cases page.",
    )

    if st.button("Submit my answers"):
        score = sum([
            q1.startswith("B"),
            q2.startswith("B"),
            q3.startswith("B"),
            q4.startswith("B"),
            q5.startswith("B"),
        ])
        st.session_state.quiz_score = score
        st.session_state.quiz_submitted = True

    if st.session_state.quiz_submitted:
        s = st.session_state.quiz_score
        st.metric("Your score", f"{s} / 5")
        if s == 5:
            st.balloons()
            st.success("Mastery unlocked — you understand pg_duckdb from physics to business value.")
        else:
            st.warning("Revisit **OLTP vs OLAP** and the **5 Whys** drop-downs to close the gaps. "
                       "The correct answer to every question here is **B**.")
