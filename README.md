# Online Retail Data Platform

**Start here: [`docs/Master_Guide.pdf`](docs/Master_Guide.pdf)** — a complete guide covering environment setup, architecture, data quality checks, and a line-by-line code walkthrough.

**Group 158** — Data Engineering Capstone (Cohort 1).

## What This Project Does
Extracts data from a read-only online retail database (7 tables in Supabase PostgreSQL), loads new or updated records incrementally into a local PostgreSQL data warehouse (`retail_dw`) using a fault-tolerant Python ETL pipeline, cleans and models the data with **dbt** into an analytics star schema, and answers key business questions with SQL.

```mermaid
flowchart LR
    A[(Source: Supabase<br/>schema shop, read-only)] -->|Python extract, keyset paged,<br/>updated_at watermark| B[(Warehouse<br/>staging schema)]
    B -->|dbt staging models<br/>clean + standardise| C[dbt_staging views]
    C -->|dbt marts| D[(analytics star schema)]
    D --> E[SQL analysis queries]
    B -.-> F[pipeline.watermarks<br/>pipeline.run_log]
```

## Warehouse Star Schema & Lineage
* **Warehouse ERD:** See [`docs/warehouse_erd.md`](docs/warehouse_erd.md) for full table relationships and grains.
* **dbt Lineage Graph:** See [`docs/lineage_graph.png`](docs/lineage_graph.png) for end-to-end model dependencies (`source` → `staging` → `marts`).

## Repository Structure

| Path | Purpose |
|---|---|
| `src/` | Python ETL pipeline (`config`, `db`, `extract`, `load`, `sqlbuilders`, `logger`, `runlog`, `main`) |
| `scripts/` | Connection checker (`check_connection.py`), environment loaders, and automated Data Quality Report generator (`generate_dq_report.py`) |
| `sql/warehouse_ddl.sql` | Creates `pipeline` metadata tables and typed `staging` tables |
| `sql/explore_source.sql` | Source profiling queries |
| `sql/reconcile_counts.sql` | Source vs. staging vs. mart row-count reconciliation and run history |
| `sql/analysis_queries.sql` | Five business intelligence queries on the star schema with interpretations |
| `dbt_project/` | dbt staging views (`dbt_staging`), star schema dimensions & facts (`analytics`), seeds, macros, and 53 data tests |
| `docs/` | [`Master_Guide.pdf`](docs/Master_Guide.pdf), [`data_quality_report.md`](docs/data_quality_report.md), [`data_quality_report.docx`](docs/data_quality_report.docx), [`warehouse_erd.md`](docs/warehouse_erd.md), [`COVER_PAGE.md`](docs/COVER_PAGE.md), and [`lineage_graph.png`](docs/lineage_graph.png) |
| `tests/` | 27 unit tests covering SQL builders, watermark logic, and the Data Quality Report engine |

## Setup
Full step-by-step instructions are in [`docs/Master_Guide.pdf`](docs/Master_Guide.pdf). Quickstart:

1. **Create and activate a Python 3.10–3.12 virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate

   pip install -r requirements.txt
   ```
2. **Configure credentials:** Copy `.env.example` to `.env` and fill in your read-only Supabase session pooler credentials (`SOURCE_DB_*`) and local PostgreSQL credentials (`WAREHOUSE_DB_*`). Never commit `.env`.
3. **Initialize the warehouse database:** Create an empty database named `retail_dw` in PostgreSQL and run `sql/warehouse_ddl.sql`.
4. **Verify connections:**
   ```bash
   python scripts/check_connection.py
   ```
   *(Both `SOURCE` and `WAREHOUSE` should print `ok`).*

## Running the Pipeline
```bash
# 1. Run incremental ETL load (or add --full to reload all tables)
python -m src.main

# 2. Configure dbt profile (copy dbt_project/profiles.yml.example to ~/.dbt/profiles.yml) and build models
cd dbt_project
dbt deps
dbt seed
dbt run
dbt test
cd ..

# 3. Generate live Markdown & Word Data Quality Reports
python scripts/generate_dq_report.py

# 4. Run unit tests
python -m unittest discover -s tests -v
```
Execute `sql/analysis_queries.sql` against `retail_dw` to view the five business metrics.

## Key Engineering & Design Decisions
* **Keyset Pagination & Retries:** Reads source tables in small, retry-protected pages (`ORDER BY updated_at, id`) so transient network drops never cause partial loads or duplicate rows.
* **Incremental Loading by `updated_at`:** Queries `WHERE updated_at >= watermark` (`>=` ensures same-timestamp rows are never missed) paired with idempotent `ON CONFLICT DO UPDATE` upserts.
* **Atomic Per-Table Transactions:** Data upserts and watermark updates commit in a single transaction per table; a failed table rolls back cleanly without corrupting prior tables.
* **Flag, Do Not Delete:** Source anomalies (invalid emails, negative prices, orphan foreign keys) are cleaned or flagged in staging and documented in [`docs/data_quality_report.md`](docs/data_quality_report.md) rather than silently dropped.
* **Dual Fact Tables:** Separates `fact_order_items` (line-item grain: 3,646 rows) from `fact_payments` (payment-transaction grain: 1,583 rows) to prevent fan-out double-counting.

## Known Limitations
* Dimensions use **SCD Type 1** (in-place overwrites without historical attribute tracking).
* Hard deletes in the upstream operational database are not captured by watermark-based incremental loads.
* Pipeline execution is CLI-triggered rather than scheduled via an external orchestrator (e.g., Airflow or Dagster).
