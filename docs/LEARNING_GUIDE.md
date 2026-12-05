# Online Retail Data Platform: Learning Guide

Learn the whole capstone from scratch: what every file does, why it exists, how to run it, how to prove it works, and how to defend it live.

## Part 0: Read this first

> **Honesty and rules.** The portal's capstone instructions say AI-generated content gives a zero. The Incubator Hub announcement of 30 November says Claude may be used **if you can explain everything you submit**. Ask your TA or tutor to confirm that in writing and keep it. Either way the real test is the live demo: this guide exists so that you can rebuild it, explain it and change it on the spot. The cover page must list only people who truly took part.

> **What was tested and what was not.** Tested offline: all Python files compile; 13 unit tests of the helper logic pass; every dbt SQL file and YAML file parses. **Not tested** (no database or internet was available while building): the real connection to Supabase, the loads, `dbt run`, `dbt test` and the analysis queries. You must run these yourself, and Part 5 tells you exactly what you should see. If something fails, the troubleshooting table in Part 11 and the error text will guide you.

**Your study loop for every file:** (1) read it, (2) explain each part in your own words, (3) change one thing and predict what happens, (4) run it, (5) compare. Type the commands yourself the first time.

### The deliverables (from the capstone guide) and where they are

| Deliverable | Where |
|---|---|
| GitHub repo with at least 15 commits | You create it; plan in Part 9 |
| README with architecture diagram | `README.md` |
| Warehouse ERD | `docs/warehouse_erd.md` |
| Python extract and load, incremental, chunked, retries, logging | `src/` |
| dbt models, tests, seed, lineage | `dbt_project/` |
| Analysis queries with interpretations | `sql/analysis_queries.sql` |
| Data Quality Report | `docs/data_quality_report.md` (you fill it) |
| Demo | `docs/DEMO_SCRIPT.md` |
| Cover page | `docs/COVER_PAGE.md` |

> **Companion:** `docs/CODE_COMPANION.md` (and the PDF) explains every file line by line and has an A to Z glossary. Use it whenever a word or line here is unclear.

## Part 1: The big picture in plain words

A shop runs on an **OLTP** database: built for fast small writes (place an order). Analysts need **OLAP**: big reads, history, simple shapes. So we copy data into a **warehouse** and reshape it.

```
SOURCE (shop schema)  --extract-->  STAGING (raw copy)  --dbt-->  ANALYTICS (star schema)
read-only, Supabase                  our warehouse                    facts + dimensions
```

| Term | Meaning here |
|---|---|
| ETL / ELT | Extract, Transform, Load. We load raw first, then transform inside the warehouse with dbt (ELT). |
| Staging | A raw, typed copy of each source table. No business cleaning. |
| Star schema | Facts (events with numbers) in the middle, dimensions (who, what, when) around them. |
| Grain | What one row of a fact means. Ours: one order line item. Decide this first. |
| Surrogate key | A key we create (a hash of the source ID) so the warehouse does not depend on source IDs. |
| Watermark | The newest `updated_at` already loaded, per table. Next run only fetches newer rows. |
| Incremental load | Load only new or changed rows. Full load re-copies everything. |
| Idempotent | Run it twice, get the same result. No duplicates. |
| Upsert | INSERT, or UPDATE if the key already exists. |
| dbt | Runs SQL models in order, builds dependency graph, runs tests, makes docs. |
| Lineage | The graph of what depends on what. |

**One-sentence project summary to memorise:** "We incrementally copy the shop database into staging with Python, clean it and model it as a star schema with dbt, test it, and answer business questions with SQL."

## Part 2: Set up from scratch

> **Full step-by-step installation** of Python, PostgreSQL, Git, VS Code and dbt is in `docs/SETUP_GUIDE.md`. Do that first; this part is the short version.

You can do all of this on a borrowed computer or a lab machine.

1. **Install:** Python 3.10 or newer, Git, and PostgreSQL (or use a free Supabase project as your *warehouse*, a second database separate from the source).
2. **Create the project folder** and a virtual environment:
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
3. **Create a warehouse database** called `retail_dw` (pgAdmin: right-click Databases, Create).
4. **Credentials:** copy `.env.example` to `.env`. Fill the source details from the portal (host, database, username, password). Fill the warehouse details for your own database. `.env` is in `.gitignore`, so it never reaches GitHub. **Never put passwords in README or code.**
5. **Test:** `python scripts/check_connection.py`. Success prints the source `customers` row count and your warehouse version.

> Why this order? If you cannot connect, nothing else matters. Fix connections first (the capstone guide also says so).

## Part 3: Explore the source BEFORE building (this is half the marks)

Open `sql/explore_source.sql` and run the queries in the source database, a few at a time. This teaches you the data and creates the evidence for your Data Quality Report.

| Query | Question it answers | What to record |
|---|---|---|
| E0 | Do real column types match `warehouse_ddl.sql`? | any difference (then edit the DDL) |
| E1 | How many rows, which update dates? | the overview table |
| E2 | Missing emails, phones, totals? | counts |
| E3 | Duplicate emails or SKUs? | counts, examples |
| E4 | Different spellings of status, method, country? | list of distinct values |
| E5 | Zero or negative quantity, negative prices, discount scale? | counts, min and max discount |
| E6 | Orphans? | counts |
| E7 | Header total vs sum of lines, orders without items? | counts |
| E8 | Do rows change after creation? | proves incremental loading is needed |

**Decisions you make from this (write them down):**
- Which order statuses count as revenue? Edit `revenue_order_statuses` in `dbt_project/dbt_project.yml`.
- Which payment statuses mean success? Edit `successful_payment_statuses` in the same file.
- Is `discount_pct` a fraction (0.10) or a percent (10)? `stg_order_items.sql` handles both, but you must know which and say so.
- Which states and countries exist? Rebuild `seeds/state_region_map.csv` from the real values. The seed in the repo is only an example.

## Part 4: The pipeline, file by file

Read in this order. For each file: what, why, key lines, and a question to practise.

### 4.1 `src/config.py`: settings
Reads `.env` into small dataclasses (`DBConfig`, `Settings`). `_need("SOURCE_DB_HOST")` stops with a clear message if a setting is missing. **Why:** credentials stay out of code and Git. **Practise:** "Where do passwords live and why?"

### 4.2 `src/logger.py`: logging
Creates one log file per run in `logs/` and also prints to the screen. **Why:** after a failure you can read what happened. **Practise:** "How would you debug a run that failed at 3am?"

### 4.3 `src/sqlbuilders.py`: pure helpers
No database here, so it is unit tested.
- `TABLES`: each table's primary key and load mode (`full` for categories and products, `incremental` for the rest).
- `check_identifier`: allows only plain lowercase names, so table and column names can never inject SQL.
- `build_upsert_sql`: builds `INSERT ... VALUES %s ON CONFLICT (pk) DO UPDATE SET ...`. The conflict clause is what makes loads **idempotent**. The primary key is never updated; `_loaded_at` is refreshed.
- `to_rows`: turns a pandas table into tuples and converts NaN/NaT into `None` (SQL NULL).
- `max_timestamp`, `newest`, `to_datetime`: find the newest `updated_at` across chunks.

**Practise:** "What does ON CONFLICT DO UPDATE do if the same order arrives twice?"

### 4.4 `src/db.py`: connections with retries
`make_engine` builds the connection URL safely (special characters in passwords are escaped by `URL.create`). `connect_with_retries` tries `MAX_RETRIES` times, waiting `RETRY_WAIT_SECONDS`, logging each failure, and raises after the last. **Why:** networks fail briefly. **Demo:** put a wrong password in `.env`.

### 4.5 `src/extract.py`: read from source
Builds `SELECT * FROM shop.<table>`, adds `WHERE updated_at >= :wm` when a watermark exists, orders by primary key, and streams the result in chunks (`chunksize`, server-side cursor), yielding one DataFrame at a time. **Why chunks:** `order_items` is the biggest table; reading it whole may exhaust memory. **Why `>=`:** two rows can share the exact watermark time; `>` could skip one. The upsert makes re-reading harmless. **Practise:** "Why not `>`?"

### 4.6 `src/load.py`: write to warehouse
- `ensure_schema`: runs `sql/warehouse_ddl.sql` (safe to repeat).
- `get_watermark` / `set_watermark`: read and move the watermark. `GREATEST(...)` ensures it never moves backwards.
- `load_table`: opens **one transaction per table**. In full mode it deletes the staging table first. For each chunk it upserts with `execute_values` (many rows per round trip) and tracks the newest `updated_at`. At the end it saves the watermark in the same transaction.

**The key idea:** data and watermark commit together. If a chunk fails, everything for that table rolls back and the watermark does not move, so the next run safely repeats. **Practise:** "What if the pipeline crashes halfway through orders?"

### 4.7 `src/runlog.py`: run history
Writes `pipeline.run_log` (one row per run: running, success or failed, with error) and `pipeline.run_table_log` (rows per table). **Why:** proof for the demo and a trail for debugging.

### 4.8 `src/main.py`: orchestrator
Parses `--full` and `--tables`; sets up logging; connects to the warehouse; creates tables; records the run start; connects to the source (if that fails, the run is recorded as failed); loads the 7 tables in order; records success. Returns exit code 0 or 1. **Why this order:** the warehouse is needed first so even a source failure can be recorded.

### 4.9 `sql/warehouse_ddl.sql`
Creates schemas `pipeline`, `staging`, `analytics` and the control tables, and typed staging tables with `_loaded_at`. **Why typed:** staging columns have proper types (BIGINT, TIMESTAMPTZ, NUMERIC), so later maths and joins work. **Why no foreign keys in staging:** staging is a raw mirror; bad data must be able to arrive so you can detect it.

## Part 5: Run it and prove it works

| Step | Command | You should see |
|---|---|---|
| 1 | `python scripts/check_connection.py` | two "ok" lines |
| 2 | `python -m src.main` | log lines per table, "Run xxxx finished successfully", exit 0 |
| 3 | `sql/reconcile_counts.sql` A and B | staging counts equal source counts |
| 4 | `python -m src.main` again | far fewer rows (only changed ones), same totals in staging |
| 5 | reconcile query C | no rows = no duplicates |
| 6 | reconcile query D | runs recorded, watermarks set per table |
| 7 | Edit `.env` with a wrong source password, run | three retry warnings, run marked failed in `pipeline.run_log` |
| 8 | Restore the password, run | success again |

Screenshots to keep: steps 2, 3, 4, 6, 7.

## Part 6: dbt, step by step

### 6.1 What dbt does
You write `SELECT` statements ("models"); dbt turns them into views or tables in the right order, runs tests, and draws the lineage.

### 6.2 Set up
Copy `profiles.yml.example` to your dbt profiles folder (`~/.dbt/profiles.yml`) and set the `WAREHOUSE_DB_*` environment variables. Then:
```
cd dbt_project
dbt debug      # must end with "All checks passed"
dbt deps       # downloads dbt_utils
dbt seed       # loads the CSV seed
dbt run        # builds all models
dbt test       # runs all tests
```

### 6.3 Files in `dbt_project/`
| File | What and why |
|---|---|
| `dbt_project.yml` | Names the project; sets staging as views in `dbt_staging`, marts as tables in `analytics`; holds the two lists of statuses (vars). |
| `macros/generate_schema_name.sql` | Makes dbt use exactly `analytics` / `dbt_staging` instead of `analytics_analytics`. |
| `macros/sql_list.sql` | Turns a YAML list into `'a','b'` for SQL `IN (...)`. |
| `models/staging/sources.yml` | Declares our `staging.*` tables as sources and tests each primary key (14 tests). |
| `stg_*.sql` | One cleaning model per table (trim, case, nulls, flags). |
| `models/marts/dim_*.sql` | Customer (with one address and region), product (with category), date. |
| `fact_order_items.sql` | **Incremental** fact at line-item grain. |
| `fact_payments.sql` | Fact at payment-attempt grain. |
| `schema.yml` files | Tests: unique, not_null, relationships, accepted_range. |
| `tests/*.sql` | Custom tests: no negative amounts; fact rows reconcile with staging. |
| `seeds/state_region_map.csv` | Small lookup table you maintain; maps state to region. |

### 6.4 The cleaning rules, and why
- **Trim and standardise case:** "LAGOS ", "lagos" and "Lagos" must be one value.
- **Flag, do not delete:** duplicate emails get `is_duplicate_email`; you report counts instead of silently losing people.
- **Impossible values:** negative prices become NULL; a line with quantity <= 0 or a discount outside 0..1 is marked `is_valid_line = false` and excluded from the fact.
- **Discount scale:** values above 1 are divided by 100, so `discount_rate` is always a fraction. A test enforces 0..1.
- **`line_amount`:** `quantity * unit_price * (1 - discount_rate)`, rounded. We use it, not the order header total, because header totals can disagree (check E7).

### 6.5 The incremental fact explained
```
{% if is_incremental() %}
where greatest(i.updated_at, o.updated_at) >= (select max(source_updated_at) from {{ this }})
{% endif %}
```
On the first run the filter is skipped and everything is built. Later, only rows whose line **or its order** changed are rebuilt, and `delete+insert` with `unique_key` replaces them. Why include the order's `updated_at`? If an order is cancelled, the line item itself did not change, but the fact must. **Practise:** "Why `greatest(...)`?"

### 6.6 Tests, and how to read results
`dbt test` prints PASS, WARN or FAIL for each. A FAIL shows how many rows broke the rule and the SQL it ran (in `target/`). For a failed test: find the bad rows, decide whether it is a data problem (report it) or a model bug (fix it).

### 6.7 Lineage screenshot
`dbt docs generate` then `dbt docs serve`, open the lineage graph (blue circle bottom right), and screenshot the whole graph.

## Part 7: The five analysis queries
All in `sql/analysis_queries.sql`. After each, write one sentence of business interpretation.

| Query | Technique | Idea |
|---|---|---|
| Q1 monthly revenue and % change | CTE + `LAG` | compare each month with the previous one; `NULLIF` avoids divide by zero |
| Q2 top 5 products per category | `RANK() OVER (PARTITION BY ...)` | restart the ranking inside each category |
| Q3 customer lifetime value tiers | `NTILE(3)` + `CASE` | split customers into thirds: Gold, Silver, Bronze |
| Q4 payment success rate | `fact_payments`, `AVG(CASE ...)` | a rate is an average of 1s and 0s |
| Q5 new vs returning customers | first-month CTE + `FILTER` | a customer is new in the first month they buy, returning afterwards |

**Reconciliation habit:** the sum of Q1's revenue must equal the total of `line_amount` where `is_revenue`.

## Part 8: Writing the Data Quality Report
Open `docs/data_quality_report.md`. The checks are listed; the numbers are blank **on purpose**: the findings must come from your own queries. For each row: run the query, copy the count, calculate the percentage, write why it matters and what you did, and point to the model or test that handles it. "Checked, none found" is a valid result. If you did not run a check, delete the row. Finish with the reconciliation table and the test results.

## Part 9: GitHub, commits and screenshots

Make real, small commits as you finish each piece (at least 15). A natural sequence:
1. Initial project structure and README skeleton
2. `.gitignore` and `.env.example`
3. Config and logging
4. Database connections with retries
5. Warehouse DDL
6. Extract with chunking and watermark
7. Load with upsert and transaction per table
8. Run log and main entry point
9. Unit tests for helpers
10. Exploration queries
11. dbt project setup and sources
12. Staging models
13. Dimensions
14. Facts (incremental)
15. dbt tests and seed
16. Analysis queries
17. Data Quality Report
18. ERD and final README

**Never commit** `.env`, passwords, `logs/`, or `dbt_project/target/`. Check with `git status` before every commit. Screenshots to collect: successful pipeline run, second run, reconciliation counts, run_log and watermarks, failed run, `dbt test`, lineage graph, each analysis result.

## Part 10: The live demo and the questions you will get

Use `docs/DEMO_SCRIPT.md`. Practise out loud twice.

| Likely question | Strong answer |
|---|---|
| Why a staging layer? | Raw copy first, so problems stay visible and cleaning is repeatable in SQL. |
| What is your fact grain? | One row per valid order line item. |
| Why two fact tables? | Orders have many items and many payments; joining them would inflate totals. |
| How does incremental loading work? | Per-table watermark on `updated_at`; fetch rows at or after it; upsert. |
| Why `>=`? | Rows sharing the watermark timestamp must not be missed; upsert makes the repeat safe. |
| What if the run crashes halfway? | One transaction per table, so nothing partial is saved and the watermark does not move. |
| How do you avoid duplicates? | Primary key plus `ON CONFLICT DO UPDATE`; reconciliation query C proves it. |
| Why chunks? | To limit memory on the large table. |
| What happens if the database is down? | Three retries, then the run is recorded as failed. |
| What is a surrogate key and why? | A generated key, independent of the source ID; deterministic so rebuilds do not change it. |
| How does the incremental dbt model detect changes? | Compares `greatest(line updated_at, order updated_at)` with the maximum already in the fact. |
| What did you find in the data? | Your three most important Data Quality findings, with counts. |
| What would you improve? | SCD Type 2 history, scheduling, alerting, detecting deletions. |

**Be ready to modify live:** change the chunk size, add a column to a staging model, change the revenue statuses and rerun, add a test, change the top-5 to a top-3.

## Part 11: Troubleshooting

| You see | Likely cause | Fix |
|---|---|---|
| `Missing setting SOURCE_DB_HOST` | `.env` missing or incomplete | copy `.env.example` and fill it in |
| `password authentication failed` | wrong credentials | recheck the portal values; special characters are fine |
| `permission denied for schema shop` | wrong user or you wrote `orders` not `shop.orders` | use the read-only user and `shop.` prefix |
| connection timeout | network or firewall | try another network; keep SSL mode as in `.env.example` |
| `relation staging.orders does not exist` | DDL did not run | run `python -m src.main` once; check the log for DDL errors |
| `column ... does not exist` in staging | source columns differ from DDL | run E0 and edit `warehouse_ddl.sql`, then drop and rebuild staging |
| type error while loading | source type differs from staging DDL | same fix: compare E0 with the DDL |
| `dbt debug` fails | profile or env vars missing | set `WAREHOUSE_DB_*` and check the profile name `retail_dw` |
| `dbt_utils` not found | packages not installed | run `dbt deps` |
| `analytics_analytics` schema appears | macro not picked up | the macro file must be in `dbt_project/macros/` |
| a test FAILS | real data issue or logic bug | open the compiled SQL, inspect the rows, decide |
| fact rows lower than expected | invalid lines or orphan orders excluded | reconcile query E explains the difference |

## Part 12: A seven-day plan

| Day | Goal |
|---|---|
| 1 | Setup, connection check, explore the source (E0 to E8), start the Data Quality Report |
| 2 | Run the pipeline, reconcile, second run, failure demo; make commits |
| 3 | dbt debug, deps, seed (rebuilt from real states), staging models, `dbt test` |
| 4 | Dimensions and facts; set revenue and success status lists from your exploration |
| 5 | Analysis queries and interpretations; lineage screenshot |
| 6 | Finish the Data Quality Report, ERD, README, cover page |
| 7 | Rehearse the demo twice, check the Drive link, submit before 7 December 11:59 PM |

## Part 13: One-page cheat sheet

```
Pipeline:   python -m src.main [--full] [--tables orders,payments]
Unit tests: python -m unittest discover -s tests -v
dbt:        dbt debug | dbt deps | dbt seed | dbt run | dbt test | dbt docs generate
Key idea:   extract (>= watermark) -> upsert -> save watermark, all in one transaction
Star:       facts at a stated grain + dimensions with surrogate keys
Always:     explore first, flag don't delete, reconcile counts, never commit secrets
```
