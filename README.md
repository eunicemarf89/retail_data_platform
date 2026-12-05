# Online Retail Data Platform

**Start here: `docs/Master_Guide.pdf`**, one document covering setup, learning, and a line-by-line code walkthrough.

Group 158, Data Engineering Capstone (Cohort 1).

## What this project does
Reads an online-shop database (7 tables, Supabase PostgreSQL, **read-only**), copies it into our own warehouse with a Python pipeline that loads only new or changed rows, cleans it with dbt, and models it as a star schema for analysis.

```mermaid
flowchart LR
    A[(Source: Supabase<br/>schema shop, read-only)] -->|Python extract, chunked,<br/>updated_at watermark| B[(Warehouse<br/>staging schema)]
    B -->|dbt staging models<br/>clean + standardise| C[dbt_staging views]
    C -->|dbt marts| D[(analytics star schema)]
    D --> E[SQL analysis queries]
    B -.-> F[pipeline.watermarks<br/>pipeline.run_log]
```

## Folder map
| Path | Purpose |
|---|---|
| `src/` | The pipeline: config, db, extract, load, runlog, main |
| `sql/warehouse_ddl.sql` | Creates pipeline control tables and typed staging tables |
| `sql/explore_source.sql` | Profiling queries for the Data Quality Report |
| `sql/analysis_queries.sql` | Five business questions on the star schema |
| `sql/reconcile_counts.sql` | Source vs staging vs fact checks, run history |
| `dbt_project/` | Staging models, dimensions, facts, tests, seed, macros |
| `docs/` | ERD, Data Quality Report, demo script, cover page, Learning Guide, Code Companion (every line explained) |
| `tests/` | Unit tests for the Python helpers |

## Setup
New to Python, PostgreSQL or Git? Follow `docs/SETUP_GUIDE.md` (from an empty computer to a working project). Quick version:
1. Python 3.10+: `python -m venv .venv`, activate it, `pip install -r requirements.txt`.
2. Copy `.env.example` to `.env` and fill in your source and warehouse credentials (never commit `.env`).
3. Create an empty warehouse database (for example `retail_dw`).
4. `python scripts/check_connection.py` must print two "ok" lines.

## Run
```
python -m src.main                  # incremental run
python -m src.main --full           # reload everything
cd dbt_project
cp profiles.yml.example ~/.dbt/profiles.yml   # then set the WAREHOUSE_DB_* environment variables
dbt deps && dbt seed && dbt run && dbt test
dbt docs generate && dbt docs serve           # lineage graph
```
Then run `sql/analysis_queries.sql` in the warehouse.

## Design decisions
- **Incremental by `updated_at`:** `WHERE updated_at >= watermark`; `>=` so equal timestamps are never missed; upsert makes repeats harmless.
- **One transaction per table:** the data and its watermark commit together or not at all.
- **Small tables full reload** (categories, products); large tables incremental.
- **Flag, do not delete:** bad rows are flagged or nulled and counted in the Data Quality Report.
- **Two facts:** order lines and payments have different grains.

## Known limitations
Dimensions are SCD Type 1 (no history). Hard deletes in the source are not detected. No scheduler or alerting.
