# Online Retail Data Platform: Master Guide

**Everything from scratch in one document:** set up your computer, understand the project, run it, prove it works, understand every line of code, and defend it in the live demo.

## How this guide is organised

| Book | Title | Use it to |
|---|---|---|
| Book 1 | Setup Guide | Install Python, PostgreSQL, Git, VS Code and dbt; connect everything; make your first commit |
| Book 2 | Learning Guide | Understand the project, explore the data, run the pipeline and dbt, write the Data Quality Report, prepare the demo |
| Book 3 | Code Companion | Read every file line by line, with a reading primer and an A to Z glossary |

Use the **bookmarks panel** of your PDF viewer to jump straight to any part.

## The roadmap: what to read and do, in order

| Step | Do this | Read |
|---|---|---|
| 1 | Install tools, create the warehouse database, unzip the project, run the unit tests | Book 1, Parts 0 to 6 |
| 2 | Fill in `.env`, run `python scripts/check_connection.py`, set up dbt (`dbt debug`) | Book 1, Parts 7 and 8 |
| 3 | Learn the words and the big picture | Book 2, Part 1; Book 3, Part 1 (primer) |
| 4 | Explore the source data and start the Data Quality Report | Book 2, Parts 3 and 8 |
| 5 | Understand and run the pipeline; prove idempotency and the failure demo | Book 2, Parts 4 and 5; Book 3, Parts 2 to 7 |
| 6 | Understand and run dbt; collect the lineage screenshot | Book 2, Part 6; Book 3, Parts 8 to 10 |
| 7 | Run the analysis queries and write one sentence for each | Book 2, Part 7; Book 3, Part 11 |
| 8 | Commits, README, ERD, cover page, demo rehearsal | Book 2, Parts 9, 10 and 12 |
| Any time | A word you do not know | Book 3, Part 13 (glossary) |
| Any time | An error message | Book 1, Part 11; Book 2, Part 11 |

## Before you start: the ground rules

* The portal's capstone instructions say AI-generated content gives a zero, while the Incubator Hub announcement of 30 November allows Claude if you can explain everything you submit. Ask your TA or tutor to confirm in writing and keep the message. In every case the live demo decides: this guide exists so that you can rebuild, explain and change the work yourself.
* The cover page must list only people who truly took part.
* Your Data Quality Report must contain only what **your own** queries found.

## What has and has not been tested

* **Tested while building:** all Python files compile; 13 unit tests of the helper logic pass; every dbt SQL and YAML file parses; the environment loader script works.
* **Not tested** (no database or internet was available): the real Supabase connection, the data loads, `dbt run`, `dbt test` and the analysis queries. This guide tells you what you should see at each step, and the troubleshooting tables cover the likely failures. If something fails, read the exact error text first.


# Book 1: Setup Guide (from an empty computer to a working project)

Follow this in order. It takes about 60 to 90 minutes the first time. Every step says **why**, **what to do**, and **how to know it worked**. Windows is explained in full (most students use it); macOS/Linux differences are in Part 8. If you cannot install software on your computer, use the cloud path in Part 9.

> **Honest note.** The steps follow the usual installer screens of each tool. Screens change a little between versions, so follow the *idea* of each step. If a screen differs, the troubleshooting table in Part 11 and the exact error text will point you to the fix.

## Part 0: What you are installing, and why

| Tool | What it is | Why you need it |
|---|---|---|
| Python 3.11 or 3.12 | The programming language | Runs the pipeline (`src/`). |
| pip | Python's package installer (comes with Python) | Installs pandas, SQLAlchemy, dbt and the others. |
| PostgreSQL | The database server | Your **warehouse**: where staging and the star schema live. |
| pgAdmin 4 | A window for PostgreSQL (comes with it) | Run SQL, look at tables, take screenshots. |
| Git | Version control | Makes the commits your project needs. |
| GitHub account | Online home for your repo | The submission contains your repo link. |
| VS Code | A code editor | Edit files and run the terminal in one place. |

Why 3.11 or 3.12? dbt and the database driver support these well. The very newest Python release can lag behind, so avoid it for this project.

## Part 1: A folder and a terminal

1. Create a folder for your work, for example `C:\Users\<you>\projects`.
2. A **terminal** is a text window where you type commands. On Windows use **PowerShell**: press the Windows key, type `PowerShell`, press Enter. Commands in this guide are typed there and followed by Enter.
3. Useful first commands:
```
pwd            # shows which folder you are in
dir            # lists files (macOS/Linux: ls)
cd projects    # moves into a folder
```

## Part 2: Install Python

1. Go to **python.org**, open Downloads, choose Python **3.12** (or 3.11) for Windows, and run the installer.
2. **On the first screen, tick "Add python.exe to PATH"** before clicking Install. (PATH is the list of places Windows looks for programs. If you forget, `python` will not be recognised.)
3. Close PowerShell and open a new one. Check:
```
python --version
pip --version
```
**You should see:** `Python 3.12.x` and a pip version. If `python` is not recognised, see Part 11.

## Part 3: Install PostgreSQL and pgAdmin (your warehouse)

1. Go to **postgresql.org**, Download, Windows, and use the installer from EDB. Choose a current stable version (16 or newer is fine).
2. In the installer:
   - Components: keep **PostgreSQL Server**, **pgAdmin 4** and **Command Line Tools**. You can untick Stack Builder.
   - Data directory: keep the default.
   - **Password for the superuser `postgres`:** choose one and **write it down**. You cannot recover it easily.
   - Port: keep **5432**. Locale: default.
3. Finish the installer. PostgreSQL now runs in the background as a service.
4. Open **pgAdmin 4** from the Start menu. Set a master password if asked (this protects pgAdmin only). In the left tree open Servers, then PostgreSQL; enter the `postgres` password.
5. **Create the warehouse database:** right-click Databases, Create, Database, name it `retail_dw`, Save.

**You should see:** `retail_dw` under Databases.

**Optional: `psql` in PowerShell.** `psql` is PostgreSQL's command-line client. Add `C:\Program Files\PostgreSQL\<version>\bin` to PATH (Start, "Edit the system environment variables", Environment Variables, Path, Edit, New, paste the folder, OK). Then in a new PowerShell:
```
psql -U postgres -h localhost -d retail_dw -c "select version();"
```
Enter your password. A version line means it works. You can skip this; pgAdmin is enough.

## Part 4: Install Git and VS Code, and set your identity

1. **Git:** download from **git-scm.com** and accept the default options. Check in a new PowerShell: `git --version`.
2. **VS Code:** download from **code.visualstudio.com**. Open it, press Ctrl+Shift+X, search "Python", install the Microsoft Python extension.
3. Tell Git who you are (appears on commits). Use your real name and the email you will use on GitHub:
```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

## Part 5: GitHub account and an empty repository

1. Create a free account at **github.com** (verify your email).
2. Click New repository. Name it `retail-data-platform`, choose **Private** or Public as your instructor requires, **do not** add a README or .gitignore (the project already has them), then Create.
3. Copy the repository address that GitHub shows, like `https://github.com/<you>/retail-data-platform.git`.

## Part 6: Get the project onto your computer

1. Copy `retail-data-platform-rebuild.zip` to your projects folder. Right-click, **Extract All**. You get a folder `retail-data-platform` containing `README.md`, `src`, `sql`, `dbt_project`, `docs` and more.
2. Open it in VS Code: File, Open Folder, choose `retail-data-platform`. Open the terminal inside VS Code: Terminal, New Terminal (it opens in the right folder).
3. Check you are in the right place:
```
dir
```
You should see `src`, `sql`, `requirements.txt` and the other items.

### 6.1 Create a virtual environment and install packages
A **virtual environment** is a private box of Python packages for this one project, so projects never clash.
```
python -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell says "running scripts is disabled", run this once, then repeat the activate command:
```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
When it works, `(.venv)` appears at the start of your prompt. **Always activate it in each new terminal.** Then:
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```
This downloads pandas, SQLAlchemy, psycopg2-binary, python-dotenv and dbt-postgres. It takes a few minutes. Check:
```
pip list
dbt --version
```
**You should see:** the packages listed and a dbt version with the `postgres` plugin.

### 6.2 Run the offline unit tests (needs no database)
```
python -m unittest discover -s tests -v
```
**You should see:** `Ran 13 tests` and `OK`. If this passes, Python and the packages are installed correctly.

### 6.3 Make your first Git commit and push
```
git init
git add .
git status
```
Read the `git status` list. **`.env` must not appear** (it does not exist yet, and it is in `.gitignore`). Then:
```
git commit -m "Initial project structure"
git branch -M main
git remote add origin https://github.com/<you>/retail-data-platform.git
git push -u origin main
```
A browser window may ask you to sign in to GitHub; do so. Refresh the GitHub page: your files appear. Making small commits like this as you progress (at least 15 in total) is a project requirement; the commit plan is in the Learning Guide, Part 9.

## Part 7: Fill in your settings

1. Copy the template to a real settings file:
```
copy .env.example .env
```
2. Open `.env` in VS Code and fill it in. The **source** values come from the course portal (host, database, username, password). The **warehouse** values are for the PostgreSQL you just installed:

| Setting | Value |
|---|---|
| `SOURCE_DB_HOST` | host shown in the portal |
| `SOURCE_DB_PORT` | 5432 (or what the portal shows) |
| `SOURCE_DB_NAME` | `postgres` (as shown in the portal) |
| `SOURCE_DB_USER` | the read-only username from the portal |
| `SOURCE_DB_PASSWORD` | the password from the portal |
| `SOURCE_DB_SSLMODE` | `require` |
| `WAREHOUSE_DB_HOST` | `localhost` |
| `WAREHOUSE_DB_PORT` | `5432` |
| `WAREHOUSE_DB_NAME` | `retail_dw` |
| `WAREHOUSE_DB_USER` | `postgres` |
| `WAREHOUSE_DB_PASSWORD` | the password you chose in Part 3 |

3. **Never** commit `.env` and never paste passwords into README, code or chat.
4. Test the connections:
```
python scripts/check_connection.py
```
**You should see two lines:** `SOURCE ok. shop.customers rows: <number>` and `WAREHOUSE ok. Server version: <version>`. This is the first milestone in the capstone guide.

## Part 8: dbt setup

dbt needs its own connection file called `profiles.yml`. It does **not** read your `.env`.

1. Create dbt's folder and copy the simple profile there:
```
mkdir $env:USERPROFILE\.dbt
copy dbt_project\profiles.yml.simple $env:USERPROFILE\.dbt\profiles.yml
```
2. Open `C:\Users\<you>\.dbt\profiles.yml` and replace `YOUR_WAREHOUSE_PASSWORD` with your warehouse password. This file lives outside your project, so Git never sees it.
3. Test it:
```
cd dbt_project
dbt debug
```
**You should see:** `All checks passed!` at the end. (It needs your warehouse to exist; the schemas appear after you run the pipeline once.)
4. Download the dbt package: `dbt deps`.

**macOS/Linux differences:** use `source .venv/bin/activate` to activate; `cp` instead of `copy`; the dbt folder is `~/.dbt/`; `mkdir -p ~/.dbt && cp dbt_project/profiles.yml.simple ~/.dbt/profiles.yml`. Install Postgres with the installer from postgresql.org or Homebrew (`brew install postgresql`), Python from python.org or your package manager.

## Part 9: No admin rights, or cannot install? Use the cloud

- **GitHub Codespaces** (free allowance for students): on your repo page choose Code, Codespaces, Create. You get VS Code in the browser with Python and a terminal. Run `pip install -r requirements.txt` there.
- **Warehouse without installing PostgreSQL:** create a free project at **supabase.com** (separate from the course's source database) and use its connection details as the `WAREHOUSE_DB_*` values. Use `WAREHOUSE_DB_SSLMODE=require`.
- A **phone** cannot run the project; use it only to read these guides.

## Part 10: The "ready to start" checklist

Tick every line before you begin the project work.

- [ ] `python --version` shows 3.11 or 3.12
- [ ] `(.venv)` appears in the terminal, and `pip list` shows pandas, SQLAlchemy and dbt-postgres
- [ ] Unit tests: `Ran 13 tests ... OK`
- [ ] pgAdmin opens, and the `retail_dw` database exists
- [ ] `git --version` works, and your first commit is on GitHub
- [ ] `.env` filled in and **not** shown by `git status`
- [ ] `python scripts/check_connection.py` prints both "ok" lines
- [ ] `dbt debug` ends with "All checks passed!"

## Part 11: Troubleshooting setup

| You see | Why | Fix |
|---|---|---|
| `'python' is not recognized` | Python not on PATH | Re-run the installer, choose Modify or Repair, tick Add to PATH; open a new terminal |
| `pip` not found | same | use `python -m pip ...` |
| `Activate.ps1 cannot be loaded ... disabled` | PowerShell policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again |
| `(.venv)` missing after reopening terminal | each terminal must activate | run `.venv\Scripts\Activate.ps1` |
| `error: Microsoft Visual C++ 14.0 required` while installing | a package tried to compile | use Python 3.11 or 3.12; psycopg2-binary has ready-made files for them |
| `No matching distribution found` | no internet, or very new Python | check network; install Python 3.12 |
| `psql` not recognized | PostgreSQL bin folder not on PATH | add it (Part 3), or just use pgAdmin |
| `password authentication failed for user "postgres"` | wrong password | use the password from the PostgreSQL install; reset it in pgAdmin if forgotten |
| `connection refused` on localhost:5432 | PostgreSQL not running or other port | Start, Services, start `postgresql-x64-<version>`; check the port in the installer notes |
| `database "retail_dw" does not exist` | not created | create it in pgAdmin (Part 3) |
| `Missing setting ...` | `.env` missing or a blank value | `copy .env.example .env` and fill it in |
| `check_connection` source fails | wrong portal credentials or network | recheck host, user, password; try another network |
| `dbt debug` cannot find profile | `profiles.yml` not in `.dbt` folder | redo Part 8 step 1; profile name must be `retail_dw` |
| `dbt deps` fails | no internet | retry on another network |
| `git push` rejected or asks for login | not signed in | sign in through the browser window; check the remote URL with `git remote -v` |
| `fatal: not a git repository` | wrong folder | `cd` into `retail-data-platform` |
| `.env` shows in `git status` | `.gitignore` missing or the file was already tracked | `git rm --cached .env`, confirm `.gitignore` lists `.env` |

## Part 12: Your daily routine

```
cd C:\Users\<you>\projects\retail-data-platform
.venv\Scripts\Activate.ps1
git pull                      # only if teammates push too
# ... work ...
git status
git add <files you changed>
git commit -m "Describe what you did"
git push
```

When setup is done, go on with **Book 2 (Learning Guide), Part 3** (explore the source), then Part 4 and Part 5.


# Book 2: Learning Guide (understand it, run it, prove it, defend it)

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

> **Companion:** **Book 3** of this guide (also `docs/CODE_COMPANION.md`) explains every file line by line and has an A to Z glossary. Use it whenever a word or line here is unclear.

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

> **Full step-by-step installation** of Python, PostgreSQL, Git, VS Code and dbt is **Book 1** of this guide (also `docs/SETUP_GUIDE.md`). Do that first; this part is the short version.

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


# Book 3: Code Companion (every file, line by line, with glossary)

This companion explains the whole project so you can rebuild it, change it and defend it. It does not replace Book 2 (the Learning Guide): Book 2 says *what* and *why* at project level; this one explains the code itself, line by line.

## How to use this companion

1. Read Part 1 (the reading primer) once. It explains the words that appear everywhere.
2. For each file, read the code block, then the explanation under it. The numbers at the left of each code line are real line numbers from your files.
3. Cover the explanation and try to say each line in your own words. Then check yourself.
4. Part 13 is a glossary: every technical word in alphabetical order.

## Part 1: The reading primer

### 1.1 Python words you will meet

| Word or symbol | What it means |
|---|---|
| file / module | A `.py` file. Python calls a file a module. Other files can use its contents. |
| `import x` | Bring the module `x` into this file so you can use it as `x.something`. |
| `from x import y` | Bring just `y` out of module `x`, so you can write `y` directly. |
| `def name(a, b):` | Define a function called `name` that takes inputs `a` and `b`. The indented lines below are its body. |
| `return` | Send a value back to whoever called the function and stop. |
| parameter / argument | A parameter is the name in the definition. An argument is the real value you pass in. |
| `x: str` | A **type hint**: a note that x should be text. Python does not enforce it; it helps readers. |
| `-> int` | A type hint for what the function returns. |
| `=` | Store a value: `x = 5`. |
| `==` | Compare: is the left equal to the right? |
| `is None` | Is the value "nothing"? `None` is Python's empty value (SQL calls it NULL). |
| string | Text in quotes: `"hello"`. |
| f-string | A string starting with `f` where `{name}` is replaced by the variable's value: `f"Hi {name}"`. |
| list | An ordered collection: `["a", "b"]`. |
| tuple | Like a list but fixed: `("a", "b")`. |
| dict | Key and value pairs: `{"name": "Ama"}`. Look up with `d["name"]`. |
| list comprehension | A short loop that builds a list: `[c for c in cols if c != "id"]` means "every c in cols, except id". |
| `if / elif / else` | Do something only when a condition is true. |
| `for x in items:` | Repeat for each item. |
| `try / except / finally` | `try` runs code that might fail. `except` runs if it fails. `finally` always runs, failure or not. |
| `raise` | Deliberately cause an error (an "exception"). |
| `with ... as x:` | Open something, use it, and close it automatically at the end, even if an error happens. |
| class | A blueprint for objects that hold data and behaviour. |
| `@dataclass` | A shortcut that writes the boring parts of a data-holding class for you. `frozen=True` means the values cannot change after creation. |
| `yield` | Like `return`, but the function pauses and can give back many values one at a time. A function with `yield` is a **generator**. |
| `__name__ == "__main__"` | True only when you run this file directly (not when another file imports it). |
| `log.info(...)` | Write a message to the log. `info`, `warning`, `error` are severity levels. |
| `%s`, `%d` | Placeholders inside log messages: `%s` for text, `%d` for whole numbers. |
| `*args`, `**kwargs` | Not used in this project; you may see them elsewhere. |
| `_name` | A leading underscore is a hint that the name is private to the file. |

### 1.2 SQL words you will meet

| Word | Meaning |
|---|---|
| `SELECT cols` | Choose which columns to show. |
| `FROM t` | Which table. |
| `WHERE cond` | Keep only rows that satisfy a condition. |
| `JOIN ... ON a = b` | Combine two tables by matching a column. |
| `LEFT JOIN` | Keep every row from the left table, with NULLs when there is no match. |
| `GROUP BY` | Put rows into buckets so you can aggregate (COUNT, SUM, AVG). |
| `HAVING` | Filter buckets after grouping. |
| `ORDER BY` | Sort. `DESC` means largest first. |
| `LIMIT n` | Keep only the first n rows. |
| `AS` | Give a name (alias) to a column or table. |
| CTE: `WITH x AS (...)` | A named temporary result you can use in the main query. |
| window function: `f() OVER (...)` | Calculates across rows without collapsing them. `PARTITION BY` restarts inside each group; `ORDER BY` sets the order. |
| `CASE WHEN ... THEN ... END` | If-else in SQL. |
| `COALESCE(a, b)` | The first value that is not NULL. |
| `NULLIF(a, b)` | Returns NULL if a equals b, otherwise a. (Used to turn empty text into NULL, and to avoid dividing by zero.) |
| `::type` | Convert to a type: `x::int`. |
| `~` | Matches a regular expression (a pattern). |
| `trim`, `lower`, `upper`, `initcap` | Remove spaces; all lowercase; all uppercase; Capitalise Each Word. |
| `INSERT`, `UPDATE`, `DELETE` | Add, change, remove rows. |
| `ON CONFLICT (pk) DO UPDATE` | Upsert: insert, or update if that key already exists. |
| `CREATE TABLE IF NOT EXISTS` | Create it only if it is not already there (safe to repeat). |
| schema | A folder inside a database that groups tables. |
| `PRIMARY KEY` | The column that uniquely identifies a row. |
| transaction | A group of statements that all succeed or all fail. |
| `EXCLUDED` | In an upsert, the row you tried to insert. |
| `FILTER (WHERE ...)` | Apply an aggregate to only some rows: `count(*) FILTER (WHERE x > 1)`. |

### 1.3 dbt words you will meet

| Word | Meaning |
|---|---|
| model | A `.sql` file containing one SELECT. dbt turns it into a view or table. |
| `{{ ref('x') }}` | "Use the model x." dbt fills in the real table name and learns the dependency. |
| `{{ source('staging','orders') }}` | "Use the raw table declared in sources.yml." |
| `{{ config(...) }}` | Settings for this model (table or incremental, unique key...). |
| `{{ var('x') }}` | Read a setting from `dbt_project.yml`. |
| `{% if is_incremental() %}` | Code that runs only on later builds of an incremental model. |
| `{{ this }}` | The table this model is building. |
| macro | A reusable snippet of Jinja/SQL, like a function. |
| seed | A small CSV that dbt loads as a table. |
| test | A rule that fails if bad rows exist. |
| `{{ ... }}` and `{% ... %}` | **Jinja**: a templating language. `{{ }}` prints a value; `{% %}` runs logic. dbt processes it before sending SQL to the database. |

### 1.4 Git words

| Word | Meaning |
|---|---|
| repository (repo) | The project folder tracked by Git. |
| commit | A saved snapshot with a message. |
| `git add` | Choose what goes into the next commit. |
| `git commit -m "msg"` | Save the snapshot. |
| `git push` | Upload commits to GitHub. |
| `.gitignore` | A list of files Git must never track (passwords, logs). |

## Part 2: `src/config.py` (settings)

**Job:** read settings (passwords, hosts, tuning numbers) from a `.env` file, so no secrets live in code.

```
  1  """Load settings from the .env file.
  2  
  3  Why this file exists: credentials must never be written inside code or Git.
  4  Every other file asks this one for its settings.
  5  """
  6  import os
  7  from dataclasses import dataclass
  8  from pathlib import Path
  9  
 10  from dotenv import load_dotenv
 11  
 12  PROJECT_ROOT = Path(__file__).resolve().parent.parent
 13  load_dotenv(PROJECT_ROOT / ".env")
```

- **1-5** A docstring: a triple-quoted description of the file. Python ignores it; humans read it.
- **6** `import os`: gives access to the operating system, including environment variables.
- **7** `dataclass`: the shortcut for data-holding classes (used below).
- **8** `Path`: a clean way to work with file and folder paths.
- **10** `load_dotenv`: from the `python-dotenv` package. It reads the `.env` file and puts each line into the environment.
- **12** `Path(__file__)` is this file's location. `.resolve()` makes it a full path. `.parent` goes up one folder (to `src`), the second `.parent` goes up again (to the project root). `PROJECT_ROOT` is therefore the project folder, found no matter where you run Python from.
- **13** Read the `.env` file at that root. After this line `os.environ` contains your settings.

```
 16  @dataclass(frozen=True)
 17  class DBConfig:
 18      host: str
 19      port: int
 20      name: str
 21      user: str
 22      password: str
 23      sslmode: str
 24  
 25  
 26  @dataclass(frozen=True)
 27  class Settings:
 28      source: DBConfig
 29      warehouse: DBConfig
 30      chunk_size: int
 31      max_retries: int
 32      retry_wait_seconds: int
```

- **16** `@dataclass(frozen=True)` decorates the class below it: Python writes the setup code for you, and `frozen` stops anyone changing a setting by accident.
- **17-23** `DBConfig` holds everything needed for one database connection: host (server address), port (door number, 5432 by default for Postgres), name (database), user, password, sslmode (how encrypted the connection must be).
- **26-32** `Settings` groups two `DBConfig` objects (source and warehouse) plus three tuning numbers: `chunk_size` (rows per read), `max_retries` (connection attempts), `retry_wait_seconds` (pause between attempts).

```
 35  def _need(var: str) -> str:
 36      value = os.environ.get(var, "").strip()
 37      if not value:
 38          raise RuntimeError(f"Missing setting {var}. Fill it in your .env file.")
 39      return value
 40  
 41  
 42  def _db(prefix: str) -> DBConfig:
 43      return DBConfig(
 44          host=_need(f"{prefix}_DB_HOST"),
 45          port=int(os.environ.get(f"{prefix}_DB_PORT", "5432")),
 46          name=_need(f"{prefix}_DB_NAME"),
 47          user=_need(f"{prefix}_DB_USER"),
 48          password=os.environ.get(f"{prefix}_DB_PASSWORD", ""),
 49          sslmode=os.environ.get(f"{prefix}_DB_SSLMODE", "prefer"),
 50      )
 51  
 52  
 53  def load_settings() -> Settings:
 54      return Settings(
 55          source=_db("SOURCE"),
 56          warehouse=_db("WAREHOUSE"),
 57          chunk_size=int(os.environ.get("EXTRACT_CHUNK_SIZE", "5000")),
 58          max_retries=int(os.environ.get("MAX_RETRIES", "3")),
 59          retry_wait_seconds=int(os.environ.get("RETRY_WAIT_SECONDS", "5")),
 60      )
```

- **35** `_need` is a helper that insists a setting exists. The underscore marks it as internal.
- **36** `os.environ.get(var, "")` looks up the setting, using empty text if missing. `.strip()` removes spaces around it.
- **37-38** If it is empty, `raise RuntimeError(...)` stops the program with a clear message telling you which setting to fill.
- **42-50** `_db(prefix)` builds one `DBConfig`. `f"{prefix}_DB_HOST"` becomes `SOURCE_DB_HOST` or `WAREHOUSE_DB_HOST`, so one function serves both databases. `int(...)` converts text "5432" into the number 5432. Settings with a default (port, password, sslmode) use `.get(name, default)`; required ones use `_need`.
- **53-60** `load_settings()` is the function the rest of the project calls. It builds the full `Settings` object. `os.environ.get("EXTRACT_CHUNK_SIZE", "5000")` means "use the .env value, or 5000 if absent".

**Why it matters:** change a password in one place; nothing else is touched. **Defend it:** "Secrets are read from the environment, so they never enter Git."

## Part 3: `src/logger.py` (logging)

```
  5  import logging
  6  import sys
  7  from datetime import datetime, timezone
  8  
  9  from src.config import PROJECT_ROOT
 10  
 11  
 12  def setup_logging(run_id: str) -> str:
 13      log_dir = PROJECT_ROOT / "logs"
 14      log_dir.mkdir(exist_ok=True)
 15      stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
 16      path = log_dir / f"run_{stamp}_{run_id}.log"
 17  
 18      root = logging.getLogger()
 19      root.setLevel(logging.INFO)
 20      root.handlers.clear()
 21      fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
 22      for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(path, encoding="ut
       f-8")):
 23          handler.setFormatter(fmt)
 24          root.addHandler(handler)
 25      return str(path)
```

- **5-7** `logging` is Python's built-in logging system. `sys` gives access to the screen output (`sys.stdout`). `datetime`/`timezone` give the current time.
- **9** Re-use `PROJECT_ROOT` from config.
- **12** `setup_logging(run_id)` is called once at the start; it returns the log file's path as text (`-> str`).
- **13-14** Make a `logs` folder if it does not exist (`exist_ok=True` means "no error if it already exists").
- **15** `datetime.now(timezone.utc)` is the current time in UTC. `.strftime("%Y%m%d_%H%M%S")` formats it like `20261202_061500`.
- **16** Build the log file name: `logs/run_20261202_061500_ab12cd34.log`. The `/` operator joins path pieces.
- **18** `getLogger()` with no name returns the **root logger**, the parent of all loggers in the program.
- **19** Record messages of level INFO and above.
- **20** Remove any handlers already attached, so messages are not printed twice if setup runs again.
- **21** A **formatter** decides how each line looks: time, level (padded to 7 characters), logger name, then the message.
- **22-24** Create two **handlers**: one prints to the screen, one writes to the file. The loop gives both the same format and attaches both to the root logger.
- **25** Return the path so `main.py` can print it.

**Why it matters:** the same messages go to the screen (live) and a file (evidence).

## Part 4: `src/sqlbuilders.py` (pure helpers)

**Job:** small functions that need no database, so we can unit test them.

```
  6  import re
  7  
  8  import pandas as pd
  9  
 10  TABLES = {
 11      # table: (primary key columns, load mode)
 12      "categories": (["category_id"], "full"),
 13      "products": (["product_id"], "full"),
 14      "customers": (["customer_id"], "incremental"),
 15      "addresses": (["address_id"], "incremental"),
 16      "orders": (["order_id"], "incremental"),
 17      "order_items": (["order_item_id"], "incremental"),
 18      "payments": (["payment_id"], "incremental"),
 19  }
 20  
 21  _IDENT = re.compile(r"^[a-z_][a-z0-9_]*$")
 22  
 23  
 24  def check_identifier(name: str) -> str:
 25      """Only allow plain lowercase names, so we never paste unsafe text into SQL."""
 26      if not _IDENT.match(name):
 27          raise ValueError(f"Unsafe SQL identifier: {name!r}")
 28      return name
```

- **6** `re` is the regular expression module (pattern matching on text).
- **8** `pandas` (nicknamed `pd`) handles tables of data in Python. A table is a **DataFrame**.
- **10-19** `TABLES` is a dictionary. Each key is a table name; each value is a pair: the primary key columns (a list) and the load mode. `categories` and `products` are `"full"` (small, reloaded every time); the other five are `"incremental"`. This dictionary is also a **whitelist**: only these names are allowed in the project.
- **21** `_IDENT` is a compiled pattern: `^` start, `[a-z_]` first character a lowercase letter or underscore, `[a-z0-9_]*` then any number of lowercase letters, digits or underscores, `$` end. So `order_items` passes and `orders; DROP TABLE x` fails.
- **24-28** `check_identifier` tests a name against the pattern. If it does not match, `raise ValueError`. `{name!r}` prints the name with quotes so you can see odd characters. If it passes, the name is returned. **Why:** table and column names are pasted into SQL text; this prevents SQL injection.

```
 31  def build_upsert_sql(schema: str, table: str, columns: list, pk_cols: list) -> str:
 32      """INSERT ... ON CONFLICT DO UPDATE: makes loads idempotent (no duplicates).
 33      The single %s is filled with many rows at once by psycopg2 execute_values."""
 34      check_identifier(schema)
 35      check_identifier(table)
 36      cols = [check_identifier(c) for c in columns]
 37      pks = [check_identifier(c) for c in pk_cols]
 38      missing = [c for c in pks if c not in cols]
 39      if missing:
 40          raise ValueError(f"Primary key column(s) missing from data: {missing}")
 41      updates = [f"{c} = EXCLUDED.{c}" for c in cols if c not in pks]
 42      updates.append("_loaded_at = now()")
 43      return (
 44          f"INSERT INTO {schema}.{table} ({', '.join(cols)}) "
 45          f"VALUES %s "
 46          f"ON CONFLICT ({', '.join(pks)}) DO UPDATE SET {', '.join(updates)}"
 47      )
```

- **31** Inputs: the schema, the table, the list of columns present in the data, and the primary key columns.
- **34-37** Validate every name. `[check_identifier(c) for c in columns]` is a list comprehension: check each column and keep the result.
- **38-40** `missing` lists primary key columns that are not in the data. If there are any, stop: an upsert cannot work without its key.
- **41** Build one `col = EXCLUDED.col` text for every column that is **not** a primary key. `EXCLUDED` is the row we tried to insert.
- **42** Add `_loaded_at = now()`: every time a row is touched, record when.
- **43-47** Assemble the final text. `', '.join(cols)` glues the column names with commas. The single `%s` is a placeholder that `execute_values` later replaces with many rows at once. Example output for orders: `INSERT INTO staging.orders (order_id, status, updated_at) VALUES %s ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, updated_at = EXCLUDED.updated_at, _loaded_at = now()`.

```
 50  def to_rows(df: pd.DataFrame) -> list:
 51      """DataFrame -> list of tuples, turning NaN/NaT into None (SQL NULL)."""
 52      clean = df.astype(object).where(df.notna(), None)
 53      return [tuple(r) for r in clean.itertuples(index=False, name=None)]
 54  
 55  
 56  def max_timestamp(df: pd.DataFrame, column: str = "updated_at"):
 57      """Largest updated_at in a chunk, or None if empty / all null."""
 58      if column not in df.columns or df.empty:
 59          return None
 60      value = df[column].max()
 61      return None if pd.isna(value) else value
 62  
 63  
 64  def newest(a, b):
 65      """Return the later of two timestamps, ignoring None."""
 66      if a is None:
 67          return b
 68      if b is None:
 69          return a
 70      return max(a, b)
 71  
 72  
 73  def to_datetime(ts):
 74      """pandas Timestamp -> plain datetime (what psycopg2 expects); leaves datetimes alone."""
 75      return ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts
```

- **50-53** `to_rows`: `df.astype(object)` turns every column into plain Python objects (so numbers become normal ints, not numpy numbers). `df.notna()` marks values that are not missing; `.where(cond, None)` keeps those and replaces the others with `None`. That converts pandas' missing markers (NaN, NaT) into real NULLs. `itertuples(index=False, name=None)` yields each row as a plain tuple; the list comprehension collects them. psycopg2 needs plain tuples.
- **56-61** `max_timestamp`: the newest `updated_at` in a chunk. Returns `None` if the column is missing, the chunk is empty, or the maximum is itself missing (`pd.isna`).
- **64-70** `newest(a, b)`: later of two values, treating `None` as "nothing yet". Used to track the newest timestamp across chunks.
- **73-75** `to_datetime`: pandas Timestamps have `.to_pydatetime()` to become a normal Python datetime (what the database driver expects). `hasattr(ts, "to_pydatetime")` checks whether the object has that method; if not it is returned unchanged.

## Part 5: `src/db.py` (connections with retries)

```
  6  import logging
  7  import time
  8  
  9  from sqlalchemy import create_engine, text
 10  from sqlalchemy.engine import URL
 11  from sqlalchemy.exc import OperationalError
 12  
 13  log = logging.getLogger(__name__)
 14  
 15  
 16  def make_engine(cfg):
 17      url = URL.create(
 18          "postgresql+psycopg2",
 19          username=cfg.user, password=cfg.password,
 20          host=cfg.host, port=cfg.port, database=cfg.name,
 21      )
 22      return create_engine(
 23          url, pool_size=1, max_overflow=0, pool_pre_ping=True,
 24          connect_args={"connect_timeout": 15, "sslmode": cfg.sslmode},
 25      )
```

- **6-7** `logging`, and `time` (for pausing).
- **9-11** `create_engine` builds a **SQLAlchemy engine** (the object that manages connections). `text` marks a string as SQL. `URL` builds a connection address safely. `OperationalError` is the error raised when the database cannot be reached or login fails.
- **13** `log = logging.getLogger(__name__)`: a logger named after this file, so log lines show where they came from.
- **16** `make_engine(cfg)` receives a `DBConfig`.
- **17-21** `URL.create` assembles `postgresql+psycopg2://user:password@host:port/database`. `postgresql` is the database type; `psycopg2` is the driver (the translator between Python and PostgreSQL). Using `URL.create` instead of an f-string means characters like `@` or `#` in a password cannot break the address.
- **22-25** `create_engine` options: `pool_size=1, max_overflow=0` keep one connection open (polite to a shared database); `pool_pre_ping=True` tests a connection before using it; `connect_timeout=15` gives up after 15 seconds; `sslmode` controls encryption.

```
 28  def connect_with_retries(cfg, label, retries, wait_seconds):
 29      """Return a working engine, or raise after `retries` failed attempts."""
 30      engine = make_engine(cfg)
 31      for attempt in range(1, retries + 1):
 32          try:
 33              with engine.connect() as conn:
 34                  conn.execute(text("SELECT 1"))
 35              log.info("Connected to %s database (attempt %d)", label, attempt)
 36              return engine
 37          except OperationalError as exc:
 38              reason = str(exc).splitlines()[0] if str(exc) else "unknown error"
 39              log.warning("%s connection failed, attempt %d of %d: %s", label, attempt, retries
       , reason)
 40              if attempt == retries:
 41                  engine.dispose()
 42                  raise
 43              time.sleep(wait_seconds)
```

- **28** Inputs: config, a label for messages ("source" or "warehouse"), how many tries, how long to wait.
- **31** `range(1, retries + 1)` counts 1, 2, 3 when retries is 3.
- **32-36** `try`: open a connection (`with` closes it afterwards), run `SELECT 1` as a trivial test, log success, and return the engine.
- **37** `except OperationalError as exc`: if connecting failed, catch the error as `exc`.
- **38** Take the first line of the error message (`splitlines()[0]`) so the log is tidy.
- **39** Log a warning with the attempt number.
- **40-42** On the last attempt: close the engine (`dispose`) and `raise` the original error so the caller knows it failed.
- **43** Otherwise wait `wait_seconds` before trying again.

**Defend it:** "Three tries with a pause survive a brief network drop; after that we fail loudly, and `main.py` records the failure."

## Part 6: `src/extract.py` (reading the source)

```
  7  import logging
  8  from typing import Iterator, Optional
  9  
 10  import pandas as pd
 11  from sqlalchemy import text
 12  
 13  from src.sqlbuilders import TABLES, check_identifier
 14  
 15  log = logging.getLogger(__name__)
 16  
 17  
 18  def extract_table(source_engine, table: str, pk_cols: list, watermark: Optional[object],
 19                    chunk_size: int) -> Iterator[pd.DataFrame]:
 20      if table not in TABLES:
 21          raise ValueError(f"Unknown table {table!r}")
 22      check_identifier(table)
 23      order_by = ", ".join(check_identifier(c) for c in pk_cols)
 24      sql = f"SELECT * FROM shop.{table}"
 25      params = {}
 26      if watermark is not None:
 27          sql += " WHERE updated_at >= :wm"
 28          params["wm"] = watermark
 29      sql += f" ORDER BY {order_by}"
 30      log.info("Extracting shop.%s (%s)", table,
 31               "everything" if watermark is None else f"changed since {watermark}")
 32      with source_engine.connect() as conn:
 33          conn = conn.execution_options(stream_results=True)   # server-side cursor: no huge me
       mory spike
 34          for chunk in pd.read_sql(text(sql), conn, params=params, chunksize=chunk_size):
 35              yield chunk
```

- **8** `Iterator`, `Optional` are type-hint helpers: this function yields a stream of DataFrames; `watermark` may be missing.
- **13** Import the table whitelist and the name checker.
- **18-19** The function takes the source engine, table, key columns, the watermark (or `None`), and the chunk size. It returns an **Iterator** of DataFrames because it uses `yield`.
- **20-21** Refuse any table not in the whitelist.
- **22** Also check the name's characters.
- **23** Build `ORDER BY` text from the key columns, for example `order_id`.
- **24** Start the query: `SELECT * FROM shop.orders` (`*` means all columns; `shop.` is the schema).
- **25** `params` collects values to pass safely to the query.
- **26-28** If a watermark exists, add `WHERE updated_at >= :wm`. `:wm` is a **named parameter**: the driver substitutes the value safely, so it cannot be abused. `>=` includes rows with exactly the watermark time.
- **29** Add `ORDER BY`, so reads happen in a stable order.
- **30-31** Log what we are about to do.
- **32** Open a connection for this read.
- **33** `stream_results=True` asks PostgreSQL for a **server-side cursor**: rows are sent in batches as we ask, instead of the entire result at once.
- **34** `pd.read_sql(..., chunksize=chunk_size)` returns an iterator that yields DataFrames of up to `chunk_size` rows.
- **35** `yield chunk` hands one chunk to the caller, then pauses until the caller asks for the next. Only one chunk is in memory at a time.

## Part 7: `src/runlog.py`, `src/load.py`, `src/main.py`

### 7.1 `src/runlog.py` (run history)

```
  5  from sqlalchemy import text
  6  
  7  
  8  def start_run(wh_engine, run_id: str, mode: str):
  9      with wh_engine.begin() as conn:
 10          conn.execute(text("INSERT INTO pipeline.run_log (run_id, status, mode) VALUES (:r, 'r
       unning', :m)"),
 11                       {"r": run_id, "m": mode})
 12  
 13  
 14  def finish_run(wh_engine, run_id: str, status: str, error: str = None):
 15      with wh_engine.begin() as conn:
 16          conn.execute(text("UPDATE pipeline.run_log SET finished_at = now(), status = :s, erro
       r_message = :e "
 17                            "WHERE run_id = :r"), {"s": status, "e": error, "r": run_id})
```

- **8** `start_run`: called when a run begins.
- **9** `wh_engine.begin()` opens a **transaction** and commits it when the `with` block ends without error.
- **10-11** Insert one row into `pipeline.run_log` with status `running`. `:r` and `:m` are named parameters filled from the dictionary on line 11.
- **14-17** `finish_run`: update that same row with the end time (`now()`), final status, and an error message (`None` becomes NULL when there was no error).

```
 20  def log_table(wh_engine, run_id: str, table: str, mode: str, rows_read: int, rows_loaded: int
       ,
 21                status: str, started_at, error: str = None):
 22      with wh_engine.begin() as conn:
 23          conn.execute(text(
 24              "INSERT INTO pipeline.run_table_log (run_id, table_name, load_mode, rows_read, ro
       ws_loaded, "
 25              "status, error_message, started_at, finished_at) "
 26              "VALUES (:r, :t, :m, :rr, :rl, :s, :e, :st, now())"),
 27              {"r": run_id, "t": table, "m": mode, "rr": rows_read, "rl": rows_loaded,
 28               "s": status, "e": error, "st": started_at})
```

- **20-21** `log_table` records one row per table per run: which table, load mode, rows read and loaded, status, error, start and end times. This is what you screenshot to show how many rows each table moved.

### 7.2 `src/load.py` (writing to the warehouse)

```
  8  import logging
  9  from datetime import datetime, timezone
 10  
 11  from psycopg2.extras import execute_values
 12  from sqlalchemy import text
 13  
 14  from src.config import PROJECT_ROOT
 15  from src.extract import extract_table
 16  from src.sqlbuilders import TABLES, build_upsert_sql, max_timestamp, newest, to_datetime, to_
       rows
 17  
 18  log = logging.getLogger(__name__)
 19  DDL_FILE = PROJECT_ROOT / "sql" / "warehouse_ddl.sql"
 20  
 21  
 22  def ensure_schema(wh_engine):
 23      """Create schemas, control tables and typed staging tables if they do not exist."""
 24      with wh_engine.begin() as conn:
 25          conn.exec_driver_sql(DDL_FILE.read_text(encoding="utf-8"))
 26      log.info("Warehouse schemas and tables are ready")
 27  
 28  
 29  def get_watermark(conn, table):
 30      row = conn.execute(text("SELECT last_updated_at FROM pipeline.watermarks WHERE table_name
        = :t"),
 31                         {"t": table}).fetchone()
 32      return row[0] if row else None
```

- **11** `execute_values` is psycopg2's fast way to insert many rows in one command.
- **14-16** Import project helpers.
- **19** `DDL_FILE`: the path to `sql/warehouse_ddl.sql`.
- **22-26** `ensure_schema`: open a transaction, read the whole DDL file as text, and run it with `exec_driver_sql`. Every statement uses `IF NOT EXISTS`, so repeating it is harmless.
- **29-32** `get_watermark`: ask the control table for this table's `last_updated_at`. `.fetchone()` returns one row or `None`. `row[0]` is the first column. If the table has never been loaded, return `None`.

```
 35  def set_watermark(conn, table, ts):
 36      # GREATEST: a watermark may only move forward, never back.
 37      conn.execute(text(
 38          "INSERT INTO pipeline.watermarks (table_name, last_updated_at, updated_at) VALUES (:t
       , :ts, now()) "
 39          "ON CONFLICT (table_name) DO UPDATE SET "
 40          "last_updated_at = GREATEST(pipeline.watermarks.last_updated_at, EXCLUDED.last_update
       d_at), "
 41          "updated_at = now()"), {"t": table, "ts": ts})
```

- **35-41** `set_watermark`: upsert one row per table. The `GREATEST(old, new)` makes sure the watermark can only move forward.

```
 44  def load_table(source_engine, wh_engine, table: str, chunk_size: int, force_full: bool = Fals
       e) -> dict:
 45      pk_cols, default_mode = TABLES[table]
 46      mode = "full" if (force_full or default_mode == "full") else "incremental"
 47      started = datetime.now(timezone.utc)
 48      rows_read, newest_ts = 0, None
 49  
 50      with wh_engine.begin() as conn:                      # ONE transaction for this table
 51          watermark = None if mode == "full" else get_watermark(conn, table)
 52          if mode == "full":
 53              conn.execute(text(f"DELETE FROM staging.{table}"))     # table name is whiteliste
       d (TABLES)
 54          cur = conn.connection.cursor()
 55          try:
 56              for chunk in extract_table(source_engine, table, pk_cols, watermark, chunk_size):
 57                  if chunk.empty:
 58                      continue
 59                  sql = build_upsert_sql("staging", table, list(chunk.columns), pk_cols)
 60                  execute_values(cur, sql, to_rows(chunk), page_size=1000)
 61                  rows_read += len(chunk)
 62                  newest_ts = newest(newest_ts, max_timestamp(chunk))
 63                  log.info("  %s: loaded %d rows so far", table, rows_read)
 64          finally:
 65              cur.close()
 66          if newest_ts is not None:
 67              set_watermark(conn, table, to_datetime(newest_ts))
 68  
 69      log.info("Finished %s (%s): %d rows", table, mode, rows_read)
 70      return {"table": table, "mode": mode, "rows_read": rows_read, "rows_loaded": rows_read, "
       started": started}
```

- **44** `load_table` loads one table.
- **45** Unpack the primary keys and default mode from the whitelist.
- **46** Mode is `full` if the table is small by design or `--full` was requested; otherwise `incremental`.
- **47** Remember the start time for the run log.
- **48** `rows_read, newest_ts = 0, None` creates two variables in one line.
- **50** `with wh_engine.begin() as conn:` the single transaction for this table. Everything inside commits together or rolls back together.
- **51** Incremental tables read their watermark; full tables use `None`, which means "read everything".
- **52-53** In full mode, delete the old staging rows first. Because this is in the same transaction, if loading fails the old data comes back automatically.
- **54** Get a raw database cursor from the same connection (needed by `execute_values`). Same connection means same transaction.
- **55-65** `try ... finally`: whatever happens, close the cursor.
- **56** Loop over chunks coming from `extract_table`.
- **57-58** Skip empty chunks.
- **59** Build the upsert SQL for the columns in this chunk.
- **60** Insert the whole chunk: `to_rows(chunk)` converts it to tuples, `page_size=1000` sends 1000 rows per command.
- **61** Count rows.
- **62** Keep the newest `updated_at` seen.
- **63** Log progress.
- **66-67** If any rows arrived, save the watermark in the same transaction.
- **69-70** After the `with` block finishes without error (the commit happened), log and return a summary dictionary.

**The key idea:** if anything fails inside lines 50-67, nothing for that table is saved and the watermark does not move, so the next run simply repeats the work.

### 7.3 `src/main.py` (the conductor)

```
  8  import argparse
  9  import logging
 10  import sys
 11  import uuid
 12  from datetime import datetime, timezone
 13  from pathlib import Path
 14  
 15  if __package__ in (None, ""):                         # allow `python src/main.py` too
 16      sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
 17  
 18  from src import runlog
 19  from src.config import load_settings
 20  from src.db import connect_with_retries
 21  from src.load import ensure_schema, load_table
 22  from src.logger import setup_logging
 23  from src.sqlbuilders import TABLES
 24  
 25  log = logging.getLogger("pipeline")
 26  ORDER = ["categories", "customers", "addresses", "products", "orders", "order_items", "paymen
       ts"]
 27  
 28  
 29  def parse_args(argv):
 30      p = argparse.ArgumentParser(description="Retail data platform: extract and load")
 31      p.add_argument("--full", action="store_true", help="ignore watermarks and reload every ta
       ble")
 32      p.add_argument("--tables", help="comma-separated subset, e.g. orders,payments")
 33      return p.parse_args(argv)
```

- **8-13** Imports: `argparse` reads command-line options; `uuid` makes unique ids; `Path` and `sys` for paths.
- **15-16** If the file is run directly as `python src/main.py`, `__package__` is empty and Python cannot find the `src` package; this adds the project root to the search path. Running `python -m src.main` skips this.
- **18-23** Import the project's own modules.
- **25** A logger named "pipeline".
- **26** `ORDER`: the order in which tables load.
- **29-33** `parse_args` defines the options. `--full` is a flag (`store_true` means present = True). `--tables` takes text such as `orders,payments`.

```
 36  def main(argv=None) -> int:
 37      args = parse_args(argv)
 38      run_id = uuid.uuid4().hex[:8]
 39      log_path = setup_logging(run_id)
 40      log.info("Run %s starting. Log file: %s", run_id, log_path)
 41  
 42      tables = ORDER if not args.tables else [t.strip() for t in args.tables.split(",")]
 43      unknown = [t for t in tables if t not in TABLES]
 44      if unknown:
 45          log.error("Unknown table(s): %s", unknown)
 46          return 1
 47  
 48      try:
 49          cfg = load_settings()
 50          wh = connect_with_retries(cfg.warehouse, "warehouse", cfg.max_retries, cfg.retry_wait
       _seconds)
 51      except Exception as exc:                          # cannot even record the run
 52          log.error("Cannot start: %s", exc)
 53          return 1
 54  
 55      ensure_schema(wh)
 56      runlog.start_run(wh, run_id, "full" if args.full else "normal")
 57      try:
 58          source = connect_with_retries(cfg.source, "source", cfg.max_retries, cfg.retry_wait_s
       econds)
 59      except Exception as exc:
 60          log.error("Source database unreachable: %s", exc)
 61          runlog.finish_run(wh, run_id, "failed", f"source connection failed: {str(exc).splitli
       nes()[0]}")
 62          return 1
```

- **36** `main` returns an integer: 0 success, 1 failure.
- **37** Read the command line.
- **38** `uuid.uuid4().hex[:8]`: a random id, first eight characters, to label this run.
- **39-40** Start logging.
- **42** Either all tables, or the ones named with `--tables`, split by commas and trimmed.
- **43-46** Reject unknown table names.
- **48-53** `try`: load settings and connect to the warehouse first. If that fails, we cannot even record the run, so log and return 1.
- **55** Create schemas and tables.
- **56** Write the "running" row into the run log.
- **57-62** Now connect to the source. If it fails, record the failure in the warehouse run log (`finish_run ... "failed"`) and return 1. That is the failure your demo shows.

```
 64      total = 0
 65      for table in tables:
 66          started = datetime.now(timezone.utc)
 67          try:
 68              stats = load_table(source, wh, table, cfg.chunk_size, force_full=args.full)
 69              runlog.log_table(wh, run_id, table, stats["mode"], stats["rows_read"], stats["row
       s_loaded"],
 70                               "success", stats["started"])
 71              total += stats["rows_loaded"]
 72          except Exception as exc:
 73              log.exception("Table %s failed; its transaction was rolled back", table)
 74              runlog.log_table(wh, run_id, table, "unknown", 0, 0, "failed", started, str(exc).
       splitlines()[0])
 75              runlog.finish_run(wh, run_id, "failed", f"{table}: {str(exc).splitlines()[0]}")
 76              return 1
 77  
 78      runlog.finish_run(wh, run_id, "success")
 79      log.info("Run %s finished successfully. Rows loaded: %d", run_id, total)
 80      source.dispose()
 81      wh.dispose()
 82      return 0
 83  
 84  
 85  if __name__ == "__main__":
 86      sys.exit(main())
```

- **64** `total` counts all rows loaded.
- **65-71** For each table: remember the time, load it, write a success row to the table log, add to the total.
- **72-76** If a table fails: `log.exception` writes the full error trace to the log; record the failed table and the failed run; stop with 1. Earlier tables stay loaded; this table rolled back.
- **78-82** All good: mark the run successful, log the total, close both engines, return 0.
- **85-86** When run as a program, call `main()` and pass its return value to `sys.exit`, which becomes the process's exit code.

### 7.4 `scripts/check_connection.py`

```
  1  """Step 0 of the project: prove you can connect and read. Run: python scripts/check_connectio
       n.py"""
  2  import sys
  3  from pathlib import Path
  4  sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
  5  
  6  from sqlalchemy import text
  7  from src.config import load_settings
  8  from src.db import make_engine
  9  
 10  cfg = load_settings()
 11  src = make_engine(cfg.source)
 12  with src.connect() as conn:
 13      print("SOURCE ok. shop.customers rows:", conn.execute(text("select count(*) from shop.cus
       tomers")).scalar())
 14  wh = make_engine(cfg.warehouse)
 15  with wh.connect() as conn:
 16      print("WAREHOUSE ok. Server version:", conn.execute(text("show server_version")).scalar()
       )
```

- **1** The docstring says what the script is for.
- **2-4** `sys.path.insert(0, ...)` adds the project root to Python's search list, so `from src...` works even though this file sits in the `scripts` folder.
- **6-8** Import `text` (marks SQL), `load_settings` (reads `.env`) and `make_engine` (builds a connection engine).
- **10** Read all settings.
- **11-13** Build the source engine, open a connection, run `select count(*) from shop.customers` and print the answer. `.scalar()` returns the single value in the first row and column.
- **14-16** Do the same for the warehouse, asking PostgreSQL for its version with `show server_version`.
- If both lines print, you are connected. This is the first milestone the capstone asks you to reach.



## Part 8: The warehouse SQL (`sql/warehouse_ddl.sql`)

```
-- warehouse_ddl.sql: run automatically by the pipeline (src/load.py ensure_schema).
-- It is safe to run many times (IF NOT EXISTS). It creates:
--   1. pipeline.*  control tables (watermarks, run history)
--   2. staging.*   typed copies of the 7 source tables (raw, uncleaned)
-- The analytics.* star schema is built by dbt, not by this file (see dbt_project/ and docs/).
-- Keep this file free of the percent sign: it is sent to the driver as a raw string.

CREATE SCHEMA IF NOT EXISTS pipeline;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS pipeline.watermarks (
    table_name       TEXT PRIMARY KEY,
    last_updated_at  TIMESTAMPTZ,
    updated_at       TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS pipeline.run_log (
    run_id         TEXT PRIMARY KEY,
    started_at     TIMESTAMPTZ DEFAULT now(),
    finished_at    TIMESTAMPTZ,
    status         TEXT,
    mode           TEXT,
    error_message  TEXT
);

CREATE TABLE IF NOT EXISTS pipeline.run_table_log (
    id             BIGSERIAL PRIMARY KEY,
    run_id         TEXT,
    table_name     TEXT,
    load_mode      TEXT,
    rows_read      BIGINT,
    rows_loaded    BIGINT,
    status         TEXT,
    error_message  TEXT,
    started_at     TIMESTAMPTZ,
    finished_at    TIMESTAMPTZ
);

-- Staging tables. Types follow the source ERD. _loaded_at records when WE loaded each row.
CREATE TABLE IF NOT EXISTS staging.categories (
    category_id INT PRIMARY KEY, category_name TEXT, description TEXT,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id BIGINT PRIMARY KEY, first_name TEXT, last_name TEXT, email TEXT, phone TEXT,
    signup_date DATE, is_active BOOLEAN,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.addresses (
    address_id BIGINT PRIMARY KEY, customer_id BIGINT, address_type TEXT, address_line TEXT,
    city TEXT, state TEXT, country TEXT, postal_code TEXT, is_default BOOLEAN,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.products (
    product_id BIGINT PRIMARY KEY, category_id INT, sku TEXT, product_name TEXT,
    unit_price NUMERIC, cost_price NUMERIC, is_active BOOLEAN,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.orders (
    order_id BIGINT PRIMARY KEY, customer_id BIGINT, shipping_address_id BIGINT,
    order_date TIMESTAMPTZ, status TEXT, total_amount NUMERIC,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.order_items (
    order_item_id BIGINT PRIMARY KEY, order_id BIGINT, product_id BIGINT, quantity INT,
    unit_price NUMERIC, discount_pct NUMERIC,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE IF NOT EXISTS staging.payments (
    payment_id BIGINT PRIMARY KEY, order_id BIGINT, payment_method TEXT, payment_status TEXT,
    amount NUMERIC, transaction_ref TEXT, paid_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ, updated_at TIMESTAMPTZ, _loaded_at TIMESTAMPTZ DEFAULT now()
);
```

- **Lines starting `--`** are SQL comments: ignored by the database, read by humans.
- **`CREATE SCHEMA IF NOT EXISTS pipeline;`** makes a folder called `pipeline` inside the database, unless it already exists. Three schemas: `pipeline` (control tables), `staging` (raw copies), `analytics` (star schema, filled by dbt).
- **`pipeline.watermarks`**: one row per table. `table_name TEXT PRIMARY KEY` is the identifier; `last_updated_at TIMESTAMPTZ` is the newest `updated_at` loaded (`TIMESTAMPTZ` = timestamp with time zone); `DEFAULT now()` fills the current time when no value is given.
- **`pipeline.run_log`**: one row per run (id, start, end, status, mode, error text).
- **`pipeline.run_table_log`**: `BIGSERIAL PRIMARY KEY` is an auto-counting whole number (1, 2, 3...). One row per table per run.
- **Staging tables.** Each column has a type: `BIGINT` (large whole number), `INT` (whole number), `TEXT` (any text), `DATE`, `BOOLEAN` (true/false), `NUMERIC` (exact decimal, right for money), `TIMESTAMPTZ`. `_loaded_at TIMESTAMPTZ DEFAULT now()` records when our pipeline last wrote the row.
- **Why no foreign keys in staging?** Staging must accept data exactly as it arrives, bad rows included, so you can measure the problems.

## Part 9: The exploration SQL (`sql/explore_source.sql`)

Run these on the **source**. You are collecting evidence, not building anything.

```
-- explore_source.sql: run these in the SOURCE database (read-only) BEFORE building anything.
-- Your Data Quality Report is built from what THESE queries show. Record every number.

-- E0. Do the real column types match staging DDL? (compare with sql/warehouse_ddl.sql)
SELECT table_name, ordinal_position, column_name, data_type
FROM information_schema.columns WHERE table_schema = 'shop'
ORDER BY table_name, ordinal_position;

-- E1. Row counts and update range per table
SELECT 'categories' t, count(*) n, min(updated_at) first_upd, max(updated_at) last_upd FROM shop.c
       ategories
UNION ALL SELECT 'customers',   count(*), min(updated_at), max(updated_at) FROM shop.customers
UNION ALL SELECT 'addresses',   count(*), min(updated_at), max(updated_at) FROM shop.addresses
UNION ALL SELECT 'products',    count(*), min(updated_at), max(updated_at) FROM shop.products
UNION ALL SELECT 'orders',      count(*), min(updated_at), max(updated_at) FROM shop.orders
UNION ALL SELECT 'order_items', count(*), min(updated_at), max(updated_at) FROM shop.order_items
UNION ALL SELECT 'payments',    count(*), min(updated_at), max(updated_at) FROM shop.payments;

-- E2. NULLs in important columns
SELECT count(*) FILTER (WHERE email IS NULL)      AS null_email,
       count(*) FILTER (WHERE phone IS NULL)      AS null_phone,
       count(*) FILTER (WHERE signup_date IS NULL) AS null_signup,
       count(*) FILTER (WHERE first_name IS NULL OR trim(first_name) = '') AS blank_first_name
FROM shop.customers;
SELECT count(*) FILTER (WHERE shipping_address_id IS NULL) AS null_ship_addr,
       count(*) FILTER (WHERE total_amount IS NULL)        AS null_total,
       count(*) FILTER (WHERE order_date IS NULL)          AS null_order_date
FROM shop.orders;

-- E3. Duplicates by business meaning (not just primary key)
SELECT lower(trim(email)) AS email, count(*) FROM shop.customers
WHERE email IS NOT NULL GROUP BY 1 HAVING count(*) > 1 ORDER BY 2 DESC LIMIT 20;
SELECT sku, count(*) FROM shop.products GROUP BY sku HAVING count(*) > 1;

-- E4. Inconsistent text values: look for the same thing spelled several ways
SELECT status, count(*) FROM shop.orders GROUP BY status ORDER BY 2 DESC;
SELECT payment_method, count(*) FROM shop.payments GROUP BY payment_method ORDER BY 2 DESC;
SELECT payment_status, count(*) FROM shop.payments GROUP BY payment_status ORDER BY 2 DESC;
SELECT country, state, city, count(*) FROM shop.addresses GROUP BY 1,2,3 ORDER BY 4 DESC LIMIT 40;
SELECT count(*) FILTER (WHERE email <> lower(trim(email))) AS email_needs_cleaning,
       count(*) FILTER (WHERE first_name <> trim(first_name)) AS name_has_spaces
FROM shop.customers;

-- E5. Impossible values
SELECT count(*) FILTER (WHERE quantity <= 0)                AS bad_quantity,
       count(*) FILTER (WHERE unit_price < 0)               AS negative_price,
       count(*) FILTER (WHERE discount_pct < 0 OR discount_pct > 100) AS discount_out_of_range,
       min(discount_pct) AS min_discount, max(discount_pct) AS max_discount
FROM shop.order_items;
SELECT count(*) FILTER (WHERE unit_price < 0) AS neg_price, count(*) FILTER (WHERE cost_price > un
       it_price) AS cost_over_price
FROM shop.products;

-- E6. Orphans: child rows pointing at parents that do not exist
SELECT count(*) AS orders_no_customer FROM shop.orders o
LEFT JOIN shop.customers c USING (customer_id) WHERE c.customer_id IS NULL;
SELECT count(*) AS items_no_order FROM shop.order_items i
LEFT JOIN shop.orders o USING (order_id) WHERE o.order_id IS NULL;
SELECT count(*) AS items_no_product FROM shop.order_items i
LEFT JOIN shop.products p USING (product_id) WHERE p.product_id IS NULL;
SELECT count(*) AS payments_no_order FROM shop.payments p
LEFT JOIN shop.orders o USING (order_id) WHERE o.order_id IS NULL;

-- E7. Business-rule checks
-- Orders whose header total differs from the sum of their line items:
SELECT count(*) AS total_mismatch FROM (
  SELECT o.order_id FROM shop.orders o JOIN shop.order_items i USING (order_id)
  GROUP BY o.order_id, o.total_amount
  HAVING abs(o.total_amount - sum(i.quantity * i.unit_price * (1 - i.discount_pct))) > 1) x;
-- (If this is large, try discount_pct/100 in the formula: you are testing fraction vs percent.)
SELECT count(*) AS orders_without_items FROM shop.orders o
WHERE NOT EXISTS (SELECT 1 FROM shop.order_items i WHERE i.order_id = o.order_id);
SELECT count(*) AS paid_before_ordered FROM shop.payments p
JOIN shop.orders o USING (order_id) WHERE p.paid_at < o.order_date;
SELECT count(*) AS customers_without_orders FROM shop.customers c
WHERE NOT EXISTS (SELECT 1 FROM shop.orders o WHERE o.customer_id = c.customer_id);

-- E8. Do updates really happen? (needed to justify incremental loading)
SELECT count(*) FILTER (WHERE updated_at > created_at) AS changed_after_creation, count(*) AS tota
       l
FROM shop.orders;
```

- **E0** `information_schema.columns` is a built-in catalogue of every column in the database. This query lists column names and types for schema `shop`, so you can compare them with the staging DDL.
- **E1** `UNION ALL` stacks several small results into one list. `min(updated_at)`/`max(updated_at)` give the oldest and newest change; `count(*)` gives rows.
- **E2** `count(*) FILTER (WHERE email IS NULL)` counts only rows where the email is missing. `IS NULL` is how SQL tests for NULL (never `= NULL`). `OR trim(first_name) = ''` also catches names that are blank.
- **E3** `lower(trim(email))` normalises before comparing. `GROUP BY 1 HAVING count(*) > 1` finds values that appear more than once. `LIMIT 20` shows the first 20.
- **E4** `GROUP BY status ... ORDER BY 2 DESC` lists every distinct value with how often it appears. This is how you spot "Completed", "completed" and "COMPLETED". `email <> lower(trim(email))` is true where cleaning would change the value.
- **E5** Counts impossible values; `min(discount_pct)` and `max(discount_pct)` reveal whether discounts look like 0.10 or 10.
- **E6** `LEFT JOIN ... USING (customer_id) WHERE c.customer_id IS NULL` finds orders whose customer does not exist. The LEFT JOIN keeps every order; a NULL on the customer side means "no match". `USING (col)` is shorthand for joining on a column with the same name in both tables.
- **E7** Business rules. `HAVING abs(o.total_amount - sum(...)) > 1` compares the order header total with the sum of its lines. `NOT EXISTS (SELECT 1 ...)` finds orders with no matching items. `paid_at < order_date` finds payments dated before the order.
- **E8** `updated_at > created_at` counts rows edited after creation; if this is above zero, updates really happen and incremental loading is justified.

## Part 10: The dbt project, file by file

### 10.1 `dbt_project.yml`

```
name: retail_dw
version: "1.0.0"
config-version: 2
profile: retail_dw

model-paths: ["models"]
seed-paths: ["seeds"]
test-paths: ["tests"]
macro-paths: ["macros"]

vars:
  # Decide these AFTER you explore the real values (sql/explore_source.sql, E4).
  revenue_order_statuses: ['completed', 'delivered', 'shipped', 'paid']
  successful_payment_statuses: ['success', 'successful', 'succeeded', 'paid', 'completed', 'captur
       ed']

models:
  retail_dw:
    staging:
      +materialized: view
      +schema: dbt_staging
    marts:
      +materialized: table
      +schema: analytics

seeds:
  retail_dw:
    +schema: dbt_staging
```

- **YAML** is a configuration format: `key: value`, indentation shows nesting, `-` starts list items.
- `name`: the project name. `version`: your own version label. `config-version: 2` is dbt's file format version.
- `profile: retail_dw`: which connection profile (in `profiles.yml`) to use.
- `model-paths`, `seed-paths`, `test-paths`, `macro-paths`: folders dbt looks in.
- `vars`: project-wide settings. `revenue_order_statuses` lists the order statuses that count as revenue; `successful_payment_statuses` lists which payment statuses mean success. **You must set these from your own exploration (E4).**
- `models:` then `retail_dw:` then `staging:`: settings for everything in `models/staging`. `+materialized: view` makes them views (saved queries); `+schema: dbt_staging` places them in the `dbt_staging` schema. Marts become real tables in `analytics`.
- `seeds:` sends the seed CSV into `dbt_staging`.

### 10.2 `packages.yml` and `profiles.yml.example`

```
packages:
  - package: dbt-labs/dbt_utils
    version: 1.1.1
```

- Declares one package, `dbt_utils` from dbt-labs, version 1.1.1. `dbt deps` downloads it. We use it for `generate_surrogate_key` and `accepted_range`.

```
# Copy to ~/.dbt/profiles.yml (NOT into Git). Credentials come from environment variables.
retail_dw:
  target: dev
  outputs:
    dev:
      type: postgres
      host: "{{ env_var('WAREHOUSE_DB_HOST') }}"
      port: "{{ env_var('WAREHOUSE_DB_PORT', '5432') | as_number }}"
      user: "{{ env_var('WAREHOUSE_DB_USER') }}"
      password: "{{ env_var('WAREHOUSE_DB_PASSWORD') }}"
      dbname: "{{ env_var('WAREHOUSE_DB_NAME') }}"
      schema: analytics
      threads: 2
```

- `target: dev` is the default connection. `type: postgres` selects the adapter.
- `{{ env_var('WAREHOUSE_DB_HOST') }}` reads an environment variable, so no secrets are in the file. `| as_number` converts text to a number.
- `schema: analytics` is the default schema; `threads: 2` runs two models at once.
- You copy this to your dbt folder (`~/.dbt/profiles.yml`) and remove `.example`. It must **not** be committed with real passwords.

### 10.3 Macros

```
{#- Use the schema we ask for exactly (analytics, dbt_staging), instead of dbt's default
    "<target schema>_<custom schema>" which would create analytics_analytics. -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
```

- `{#- ... -#}` is a Jinja comment. `{% macro name(args) -%}` starts a macro.
- dbt calls this macro to decide where each model goes. By default dbt joins the profile schema and the custom schema (`analytics_analytics`). Here: if no custom schema is given, use the target's; otherwise use exactly the custom one. The `-` inside `{%- ... -%}` trims blank space.

```
{#- Turn a YAML list into a SQL list: ['a','b'] -> 'a','b' -#}
{% macro sql_list(values) -%}
    {{ "'" ~ (values | join("','")) ~ "'" }}
{%- endmacro %}
```

- Takes a list such as `['a','b']`. `values | join("','")` glues items with `','`. Surrounding quotes are added, giving `'a','b'`, which can be used inside `IN (...)`.

### 10.4 The seed

```
state,region
Greater Accra,Southern Ghana
Ashanti,Middle Belt
Western,Southern Ghana
Lagos,South West
Abuja,North Central
Rivers,South South
Kano,North West
```

- A two-column lookup table (state, region). `dbt seed` loads it into the database. **The rows are only examples.** Replace them with the real states from your exploration (E4).

### 10.5 Sources and tests (`models/staging/sources.yml`)

```
version: 2

sources:
  - name: staging
    description: "Raw copies of the shop.* tables, loaded by the Python pipeline."
    schema: staging
    tables:
      - name: categories
        columns:
          - name: category_id
            tests: [unique, not_null]
      - name: customers
        columns:
          - name: customer_id
            tests: [unique, not_null]
      - name: addresses
        columns:
          - name: address_id
            tests: [unique, not_null]
      - name: products
        columns:
          - name: product_id
            tests: [unique, not_null]
      - name: orders
        columns:
          - name: order_id
            tests: [unique, not_null]
      - name: order_items
        columns:
          - name: order_item_id
            tests: [unique, not_null]
      - name: payments
        columns:
          - name: payment_id
            tests: [unique, not_null]
```

- `version: 2` is the file format. `sources:` declares raw tables that dbt did not build. `name: staging` is the source's name; `schema: staging` is where the tables live.
- Under each table, a column with `tests: [unique, not_null]` creates two tests: **unique** (no value repeats) and **not_null** (no value is missing). 7 tables x 2 tests = 14 tests.
- Models then use `{{ source('staging', 'orders') }}`, which dbt translates into `staging.orders` and records in the lineage graph.

### 10.6 Staging models

Each staging model reads one raw table and returns a cleaned version.

```
select
    category_id,
    nullif(trim(category_name), '') as category_name,
    nullif(trim(description), '')   as description,
    created_at,
    updated_at
from {{ source('staging', 'categories') }}
```

- `nullif(trim(x), '')`: remove surrounding spaces, then turn empty text into NULL. A blank name is no name.

```
with src as (
    select * from {{ source('staging', 'customers') }}
),
cleaned as (
    select
        customer_id,
        nullif(initcap(trim(first_name)), '') as first_name,
        nullif(initcap(trim(last_name)), '')  as last_name,
        -- keep an email only if it looks like one; always lower-case it
        case when lower(trim(email)) ~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'
             then lower(trim(email)) end      as email,
        nullif(trim(phone), '')               as phone,
        signup_date,
        coalesce(is_active, false)            as is_active,
        created_at,
        updated_at
    from src
)
select
    *,
    -- flag (do not delete) customers sharing an email, so the report can count them
    (email is not null and count(*) over (partition by email) > 1) as is_duplicate_email
from cleaned
```

- `with src as (...)`: a CTE named `src` holding the raw table.
- `initcap(trim(first_name))`: removes spaces and capitalises ("  AMA " becomes "Ama").
- The email `case when ... ~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$' then lower(trim(email)) end`: the pattern after `~` means: start; one or more characters that are not `@` or whitespace; an `@`; more such characters; a dot; more such characters; end. If the text looks like an email, keep it in lowercase; otherwise the `case` returns NULL (no `else`).
- `coalesce(is_active, false)`: a missing flag counts as false.
- `count(*) over (partition by email) > 1`: a window function counting how many customers share this email. `(email is not null and ...)` makes the new column `is_duplicate_email` true for shared emails. **Flag, do not delete.**
- `select *, ... from cleaned`: all cleaned columns plus the flag.

```
select
    address_id,
    customer_id,
    lower(trim(address_type))             as address_type,
    nullif(trim(address_line), '')        as address_line,
    nullif(initcap(trim(city)), '')       as city,
    nullif(initcap(trim(state)), '')      as state,
    nullif(initcap(trim(country)), '')    as country,
    nullif(trim(postal_code), '')         as postal_code,
    coalesce(is_default, false)           as is_default,
    created_at,
    updated_at
from {{ source('staging', 'addresses') }}
```

- Standardises `address_type` to lowercase, trims text, capitalises city, state and country, and defaults a missing `is_default` to false.

```
select
    product_id,
    category_id,
    upper(trim(sku))                      as sku,
    nullif(trim(product_name), '')        as product_name,
    -- impossible prices become NULL (not deleted), so the report can count them
    case when unit_price >= 0 then unit_price end as unit_price,
    case when cost_price >= 0 then cost_price end as cost_price,
    coalesce(is_active, false)            as is_active,
    created_at,
    updated_at
from {{ source('staging', 'products') }}
```

- `upper(trim(sku))`: SKUs in one format.
- `case when unit_price >= 0 then unit_price end`: an impossible negative price becomes NULL instead of being silently kept. Same for `cost_price`.

```
select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    -- one spelling per status: lower-case, and canceled -> cancelled
    case lower(trim(status))
        when 'canceled' then 'cancelled'
        else lower(trim(status))
    end                                   as status,
    total_amount,
    created_at,
    updated_at
from {{ source('staging', 'orders') }}
```

- `case lower(trim(status)) when 'canceled' then 'cancelled' else lower(trim(status)) end`: lowercase and trim every status, and unify the two English spellings of cancelled.

```
with src as (
    select * from {{ source('staging', 'order_items') }}
),
normalised as (
    select
        order_item_id, order_id, product_id, quantity, unit_price, discount_pct,
        -- discount_rate is always a fraction 0..1. Source values above 1 are treated as percents.
        -- CHECK this against sql/explore_source.sql (E5) before trusting it.
        case
            when discount_pct is null then 0
            when discount_pct > 1 then discount_pct / 100.0
            else discount_pct
        end as discount_rate,
        created_at, updated_at
    from src
)
select
    *,
    round((quantity * unit_price * (1 - discount_rate))::numeric, 2) as line_amount,
    coalesce(quantity > 0 and unit_price >= 0 and discount_rate between 0 and 1, false) as is_vali
       d_line
from normalised
```

- First CTE `src` reads raw rows. Second CTE `normalised` adds `discount_rate`: NULL becomes 0; a value above 1 is assumed to be a percent and divided by 100 (`100.0` forces decimal division); otherwise it is already a fraction.
- Final select adds `line_amount = round((quantity * unit_price * (1 - discount_rate))::numeric, 2)`: the money for the line after the discount, rounded to 2 decimals.
- `is_valid_line` is true only if quantity is positive, price non-negative and the discount rate between 0 and 1. `coalesce(..., false)` makes unknown cases false. Bad lines are kept in staging but excluded from the fact.

```
select
    payment_id,
    order_id,
    replace(lower(trim(payment_method)), ' ', '_') as payment_method,
    lower(trim(payment_status))                    as payment_status,
    amount,
    nullif(trim(transaction_ref), '')              as transaction_ref,
    paid_at,
    created_at,
    updated_at
from {{ source('staging', 'payments') }}
```

- `replace(lower(trim(payment_method)), ' ', '_')` makes "Mobile Money" and "mobile money" become `mobile_money`. Status is lowercased and trimmed. `transaction_ref` is trimmed, with blanks turned into NULL.

### 10.7 Staging tests (`models/staging/schema.yml`)

```
version: 2

models:
  - name: stg_customers
    columns:
      - name: customer_id
        tests: [unique, not_null]
  - name: stg_products
    columns:
      - name: product_id
        tests: [unique, not_null]
      - name: category_id
        tests:
          - relationships: {to: ref('stg_categories'), field: category_id}
  - name: stg_orders
    columns:
      - name: order_id
        tests: [unique, not_null]
      - name: customer_id
        tests:
          - relationships: {to: ref('stg_customers'), field: customer_id}
      - name: status
        tests:
          - not_null:
              config: {severity: warn}
  - name: stg_order_items
    columns:
      - name: order_item_id
        tests: [unique, not_null]
      - name: order_id
        tests:
          - relationships: {to: ref('stg_orders'), field: order_id}
      - name: product_id
        tests:
          - relationships: {to: ref('stg_products'), field: product_id}
      - name: discount_rate
        tests:
          - dbt_utils.accepted_range: {min_value: 0, max_value: 1}
  - name: stg_payments
    columns:
      - name: payment_id
        tests: [unique, not_null]
      - name: order_id
        tests:
          - relationships: {to: ref('stg_orders'), field: order_id}
```

- `models:` describes models (as `sources:` described raw tables).
- `relationships: {to: ref('stg_customers'), field: customer_id}` is a **foreign key test**: every `customer_id` in orders must exist in the customers model. Orphans make it fail.
- `not_null` with `config: {severity: warn}` reports a warning instead of failing the whole run.
- `dbt_utils.accepted_range: {min_value: 0, max_value: 1}` checks `discount_rate` stays between 0 and 1.

### 10.8 Dimensions

```
with customers as (
    select * from {{ ref('stg_customers') }}
),
one_address as (
    -- exactly one address per customer: the default one, else the most recently updated
    select *
    from (
        select a.*,
               row_number() over (partition by customer_id
                                  order by is_default desc, updated_at desc) as rn
        from {{ ref('stg_addresses') }} a
    ) x
    where rn = 1
),
regions as (
    select lower(state) as state_key, region from {{ ref('state_region_map') }}
)
select
    {{ dbt_utils.generate_surrogate_key(['c.customer_id']) }} as customer_sk,
    c.customer_id,
    c.first_name,
    c.last_name,
    trim(coalesce(c.first_name, '') || ' ' || coalesce(c.last_name, '')) as full_name,
    c.email,
    c.phone,
    c.signup_date,
    c.is_active,
    c.is_duplicate_email,
    a.city,
    a.state,
    a.country,
    coalesce(r.region, 'Unmapped') as region,
    c.updated_at
from customers c
left join one_address a on a.customer_id = c.customer_id
left join regions r     on r.state_key = lower(a.state)
```

- `customers` CTE: the cleaned customers.
- `one_address` CTE: `row_number() over (partition by customer_id order by is_default desc, updated_at desc)` numbers each customer's addresses (1 = default one, or the most recently updated). `where rn = 1` keeps only that one, so every customer has at most one address row.
- `regions` CTE: the seed, with the state in lowercase for matching.
- `{{ dbt_utils.generate_surrogate_key(['c.customer_id']) }}`: builds a stable hashed key from the source id. `customer_sk` never changes between rebuilds.
- `trim(coalesce(first_name,'') || ' ' || coalesce(last_name,''))`: `||` joins text; builds the full name safely even if one part is missing.
- The two `left join`s keep every customer even without an address or region. `coalesce(r.region, 'Unmapped')` labels unmatched ones, so the report can count them.

```
select
    {{ dbt_utils.generate_surrogate_key(['p.product_id']) }} as product_sk,
    p.product_id,
    p.sku,
    p.product_name,
    p.category_id,
    coalesce(c.category_name, 'Uncategorised') as category_name,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.updated_at
from {{ ref('stg_products') }} p
left join {{ ref('stg_categories') }} c on c.category_id = p.category_id
```

- Surrogate key for the product; joins the category name from `stg_categories`; `coalesce(c.category_name, 'Uncategorised')` handles products without a category.

```
-- One row per calendar day, 2020 to 2030 (wide enough for any order date).
with days as (
    select d::date as date_day
    from generate_series('2020-01-01'::date, '2030-12-31'::date, interval '1 day') as d
)
select
    to_char(date_day, 'YYYYMMDD')::int         as date_key,
    date_day,
    extract(year from date_day)::int           as year,
    extract(quarter from date_day)::int        as quarter,
    extract(month from date_day)::int          as month,
    trim(to_char(date_day, 'Month'))           as month_name,
    to_char(date_day, 'YYYY-MM')               as year_month,
    extract(isodow from date_day)::int         as day_of_week,
    trim(to_char(date_day, 'Day'))             as day_name,
    extract(isodow from date_day) in (6, 7)    as is_weekend
from days
```

- `generate_series('2020-01-01'::date, '2030-12-31'::date, interval '1 day')` produces one row per day. `d::date` converts to a date.
- `to_char(date_day, 'YYYYMMDD')::int` makes a whole-number key like 20261202. `extract(...)` pulls year, quarter, month; `isodow` is the day of the week (1 = Monday, 7 = Sunday); `in (6, 7)` marks weekends. `to_char(..., 'Month')` gives month names; `trim` removes padding spaces.

### 10.9 Facts

```
{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='delete+insert'
) }}
-- GRAIN: one row per valid order line item.
-- INCREMENTAL: only rows whose line item OR parent order changed since the last build are reproce
       ssed.
-- delete+insert replaces changed rows, so running twice never duplicates.
with items as (
    select * from {{ ref('stg_order_items') }} where is_valid_line
),
orders as (
    select * from {{ ref('stg_orders') }}
)
select
    i.order_item_id,
    i.order_id,
    c.customer_sk,
    p.product_sk,
    to_char(o.order_date, 'YYYYMMDD')::int          as date_key,
    i.quantity,
    i.unit_price,
    i.discount_rate,
    i.line_amount,
    o.status                                        as order_status,
    o.status in ({{ sql_list(var('revenue_order_statuses')) }}) as is_revenue,
    greatest(i.updated_at, o.updated_at)            as source_updated_at
from items i
join orders o                     on o.order_id = i.order_id
left join {{ ref('dim_customer') }} c on c.customer_id = o.customer_id
left join {{ ref('dim_product') }}  p on p.product_id  = i.product_id
{% if is_incremental() %}
where greatest(i.updated_at, o.updated_at) >= (select max(source_updated_at) from {{ this }})
{% endif %}
```

- `config(...)`: `materialized='incremental'` builds the table once, then only updates it. `unique_key='order_item_id'` tells dbt which column identifies a row, so changed rows can be replaced. `incremental_strategy='delete+insert'` deletes the matching old rows and inserts the new versions.
- `items` CTE keeps only valid lines. `orders` CTE is the cleaned orders.
- Selected columns: keys to the dimensions (`customer_sk`, `product_sk`, `date_key`), the measures (`quantity`, `unit_price`, `discount_rate`, `line_amount`), the status and `is_revenue`.
- `o.status in ({{ sql_list(var('revenue_order_statuses')) }})` becomes something like `o.status in ('completed','delivered',...)`, true or false for each row. That list comes from `dbt_project.yml`.
- `greatest(i.updated_at, o.updated_at)`: the later of the two change times. Saved as `source_updated_at`.
- `join orders` (inner) drops items with no order; the `left join`s to the dimensions keep lines even if a dimension row is missing.
- `{% if is_incremental() %} where greatest(...) >= (select max(source_updated_at) from {{ this }}) {% endif %}`: on the first run this part is skipped (full build). On later runs it keeps only rows changed since the newest one already in the table.

```
-- GRAIN: one row per payment attempt. Kept separate from the order-line fact because
-- joining payments to line items would repeat each payment once per item (wrong totals).
select
    pay.payment_id,
    pay.order_id,
    c.customer_sk,
    pay.payment_method,
    pay.payment_status,
    pay.payment_status in ({{ sql_list(var('successful_payment_statuses')) }}) as is_successful,
    pay.amount,
    pay.paid_at,
    to_char(coalesce(pay.paid_at, o.order_date), 'YYYYMMDD')::int as date_key
from {{ ref('stg_payments') }} pay
join {{ ref('stg_orders') }} o on o.order_id = pay.order_id
left join {{ ref('dim_customer') }} c on c.customer_id = o.customer_id
```

- One row per payment attempt. `is_successful` uses the list of success statuses. `coalesce(pay.paid_at, o.order_date)` uses the payment date, or the order date if the payment has none, to find the `date_key`.

### 10.10 Mart tests and custom tests

```
version: 2

models:
  - name: dim_customer
    columns:
      - name: customer_sk
        tests: [unique, not_null]
      - name: customer_id
        tests: [unique, not_null]
  - name: dim_product
    columns:
      - name: product_sk
        tests: [unique, not_null]
      - name: product_id
        tests: [unique, not_null]
  - name: dim_date
    columns:
      - name: date_key
        tests: [unique, not_null]
  - name: fact_order_items
    columns:
      - name: order_item_id
        tests: [unique, not_null]
      - name: customer_sk
        tests:
          - relationships: {to: ref('dim_customer'), field: customer_sk}
      - name: product_sk
        tests:
          - relationships: {to: ref('dim_product'), field: product_sk}
      - name: date_key
        tests:
          - relationships: {to: ref('dim_date'), field: date_key}
      - name: line_amount
        tests:
          - not_null
  - name: fact_payments
    columns:
      - name: payment_id
        tests: [unique, not_null]
      - name: date_key
        tests:
          - relationships: {to: ref('dim_date'), field: date_key}
```

- Primary keys must be unique and not null; each fact key must exist in its dimension (`relationships`), so no sale points to a missing customer, product or date.

```
-- A singular test: it FAILS if this query returns any rows.
select order_item_id, line_amount
from {{ ref('fact_order_items') }}
where line_amount < 0
```

- A **singular test**: a query that should return **zero rows**. If any line has a negative amount, rows come back and the test fails.

```
-- Fails if the fact table lost (or gained) rows compared with valid staged line items
-- whose order exists. This is the reconciliation check you show in the demo.
with expected as (
    select count(*) as n
    from {{ ref('stg_order_items') }} i
    join {{ ref('stg_orders') }} o on o.order_id = i.order_id
    where i.is_valid_line
),
actual as (
    select count(*) as n from {{ ref('fact_order_items') }}
)
select expected.n as expected_rows, actual.n as actual_rows
from expected, actual
where expected.n <> actual.n
```

- Counts valid staged items that have an order (`expected`) and the rows in the fact (`actual`). It returns a row only if the two numbers differ, so the test passes when they match. This is your reconciliation proof.

## Part 11: The analysis queries (`sql/analysis_queries.sql`)

```
-- analysis_queries.sql: five business questions on the analytics star schema.
-- Prerequisite: dbt run + dbt test have succeeded. "Revenue" means is_revenue = true
-- (set by the dbt var revenue_order_statuses; confirm it against your status exploration).
-- AFTER each query, write ONE sentence of interpretation in your own words.

-- Q1. Monthly revenue with month-over-month % change (CTE + LAG).
WITH monthly AS (
    SELECT date_trunc('month', d.date_day)::date AS month,
           SUM(f.line_amount)                    AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.date_key
    WHERE f.is_revenue
    GROUP BY 1
)
SELECT month,
       revenue,
       LAG(revenue) OVER (ORDER BY month) AS previous_month,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS pct_change
FROM monthly
ORDER BY month;
-- Interpretation: ______________________________________________

-- Q2. Top 5 products by revenue inside each category (RANK + PARTITION BY).
WITH product_revenue AS (
    SELECT p.category_name, p.product_name, SUM(f.line_amount) AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_product p ON p.product_sk = f.product_sk
    WHERE f.is_revenue
    GROUP BY p.category_name, p.product_name
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rank_in_category
    FROM product_revenue
)
SELECT category_name, rank_in_category, product_name, revenue
FROM ranked
WHERE rank_in_category <= 5
ORDER BY category_name, rank_in_category;
-- Interpretation: ______________________________________________

-- Q3. Customer lifetime value with Gold / Silver / Bronze tiers (NTILE + CASE).
WITH ltv AS (
    SELECT c.customer_sk, c.full_name, SUM(f.line_amount) AS lifetime_value
    FROM analytics.fact_order_items f
    JOIN analytics.dim_customer c ON c.customer_sk = f.customer_sk
    WHERE f.is_revenue
    GROUP BY c.customer_sk, c.full_name
),
tiered AS (
    SELECT *, NTILE(3) OVER (ORDER BY lifetime_value DESC) AS bucket FROM ltv
)
SELECT full_name, lifetime_value,
       CASE bucket WHEN 1 THEN 'Gold' WHEN 2 THEN 'Silver' ELSE 'Bronze' END AS tier
FROM tiered
ORDER BY lifetime_value DESC;
-- Interpretation: ______________________________________________

-- Q4. Payment success rate by method (grain: one payment attempt, from fact_payments).
SELECT payment_method,
       COUNT(*)                                          AS attempts,
       SUM(CASE WHEN is_successful THEN 1 ELSE 0 END)    AS successful,
       ROUND(100.0 * AVG(CASE WHEN is_successful THEN 1 ELSE 0 END), 2) AS success_rate_pct
FROM analytics.fact_payments
GROUP BY payment_method
ORDER BY success_rate_pct DESC;
-- Interpretation: ______________________________________________

-- Q5. New vs returning customers per month.
WITH customer_months AS (
    SELECT f.customer_sk, date_trunc('month', d.date_day)::date AS month
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.date_key
    WHERE f.is_revenue
    GROUP BY 1, 2
),
first_month AS (
    SELECT customer_sk, MIN(month) AS first_month FROM customer_months GROUP BY customer_sk
)
SELECT cm.month,
       COUNT(*) FILTER (WHERE cm.month = fm.first_month) AS new_customers,
       COUNT(*) FILTER (WHERE cm.month >  fm.first_month) AS returning_customers
FROM customer_months cm
JOIN first_month fm USING (customer_sk)
GROUP BY cm.month
ORDER BY cm.month;
-- Interpretation: ______________________________________________
```

- **Q1** `date_trunc('month', d.date_day)::date` turns any date into the first day of its month. `where f.is_revenue` keeps only revenue orders. `LAG(revenue) OVER (ORDER BY month)` fetches the previous month's revenue. `pct_change = 100 * (this - previous) / previous`; `NULLIF(..., 0)` avoids dividing by zero; `ROUND(x, 2)` two decimals.
- **Q2** First CTE sums revenue per product within its category. Second CTE ranks them: `RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC)` restarts at 1 for each category. The final query keeps ranks 1 to 5.
- **Q3** `lifetime_value` is a customer's total revenue. `NTILE(3) OVER (ORDER BY lifetime_value DESC)` splits customers into three equal groups: 1 = top third. `CASE bucket WHEN 1 THEN 'Gold' ...` names them.
- **Q4** `CASE WHEN is_successful THEN 1 ELSE 0 END` turns true/false into 1/0; the average of those values is the success rate; `100.0 *` makes it a percent.
- **Q5** `customer_months` lists each customer's buying months. `first_month` finds each customer's earliest month. `count(*) FILTER (WHERE cm.month = fm.first_month)` counts customers buying in their first month (new); `cm.month > fm.first_month` counts those who bought in a later month (returning). `JOIN ... USING (customer_sk)` matches on the shared column.

## Part 12: Remaining files

### 12.1 `sql/reconcile_counts.sql`
Five groups of proof queries: source counts (A), staging counts (B, must equal A), duplicate check (C, should return no rows), run history (D), and fact versus valid staged items (E). The `UNION ALL` pattern is the same as in E1.

### 12.2 `requirements.txt`
The Python packages to install with `pip install -r requirements.txt`: **pandas** (tables of data), **sqlalchemy** (database toolkit), **psycopg2-binary** (PostgreSQL driver), **python-dotenv** (reads `.env`), **dbt-postgres** (dbt for PostgreSQL). `>=` means "this version or newer".

### 12.3 `.env.example`
A template listing every setting with blank secrets. You copy it to `.env`, fill it, and never commit `.env`.

### 12.4 `.gitignore`
Lists what Git must ignore: `.env` (secrets), `.venv/` (the virtual environment), `__pycache__/` (Python's compiled cache), `logs/*` (run logs), and dbt's generated folders `target/`, `dbt_packages/`, `logs/`.

### 12.5 `tests/test_sqlbuilders.py`
Unit tests for the helpers. `unittest.TestCase` classes group tests; each `def test_...` checks one behaviour. `self.assertEqual(a, b)` fails if a and b differ; `with self.assertRaises(ValueError):` passes only if the code inside raises that error. Run them with `python -m unittest discover -s tests -v`.

### 12.6 Documents
`README.md`, `docs/warehouse_erd.md` (the Mermaid diagram: `erDiagram` draws entities; `||--o{` means "one to many"), `docs/data_quality_report.md`, `docs/DEMO_SCRIPT.md`, `docs/COVER_PAGE.md`.



## Part 13: Glossary (every technical word, A to Z)

| Word | Plain meaning |
|---|---|
| Aggregate | A function that turns many rows into one value: COUNT, SUM, AVG, MIN, MAX. |
| Alias | A short or friendly name given with `AS`. |
| Analytics schema | Where the finished star schema lives. |
| Argument | A value you give to a function when you call it. |
| Atomic | All or nothing: a transaction either fully happens or not at all. |
| Batch / chunk | A group of rows handled together. |
| BIGINT / INT | Whole-number types; BIGINT holds larger numbers. |
| BOOLEAN | True or false. |
| Cardinality | How many rows relate to how many (one-to-many etc.). |
| Cast (`::`) | Convert a value from one type to another. |
| Commit | Make a transaction's changes permanent. |
| Connection pool | A small set of reusable open database connections. |
| Constraint | A rule enforced by the database (primary key, not null, unique, foreign key). |
| Cursor | A pointer that reads query results a few rows at a time. |
| CTE | Common Table Expression: `WITH name AS (...)`, a named temporary result. |
| DataFrame | pandas' table object. |
| DDL | Data Definition Language: CREATE, ALTER, DROP (shape of the database). |
| Dependency | One thing that must exist or run before another. |
| Dimension | A table describing who, what, where or when (customer, product, date). |
| Dispose | Close an engine and release its connections. |
| DML | Data Manipulation Language: INSERT, UPDATE, DELETE. |
| Docstring | Triple-quoted text at the top of a file or function describing it. |
| dbt | A tool that runs SQL models in dependency order, with tests and documentation. |
| Driver | The software that lets Python talk to a database (psycopg2). |
| ELT | Extract, Load, Transform: load raw data first, transform inside the warehouse. |
| Engine | SQLAlchemy's object that manages connections to one database. |
| Environment variable | A setting stored outside the code (read with `os.environ`). |
| ERD | Entity-Relationship Diagram: a picture of tables and how they link. |
| Exception | An error raised while a program runs. |
| Exit code | The number a program returns to the system: 0 success, non-zero failure. |
| Fact table | A table of events with numbers to measure (order lines, payments). |
| Foreign key | A column that must match a primary key in another table. |
| Full load | Delete and reload the whole table. |
| Generator | A function using `yield` that produces values one at a time. |
| Grain | What one row of a fact table represents. |
| Idempotent | Running it again gives the same result; no duplicates. |
| Incremental load | Load only new or changed rows. |
| Index (database) | A structure that makes lookups faster. |
| Jinja | The templating language dbt uses (`{{ }}` and `{% %}`). |
| Lineage | The graph of what depends on what. |
| Log level | Importance of a log message: INFO, WARNING, ERROR. |
| Macro | A reusable snippet in dbt. |
| Materialization | How dbt stores a model: view, table, incremental. |
| Memory spike | A sudden jump in memory use, for example from loading a huge table at once. |
| Model (dbt) | One `.sql` file containing a SELECT. |
| Module | A Python file that can be imported. |
| Named parameter | A placeholder like `:wm` filled in safely by the driver. |
| NULL / None | The absence of a value (SQL / Python). |
| OLTP | Online Transaction Processing: the live shop database (many small writes). |
| OLAP | Online Analytical Processing: reading and summarising large amounts of data. |
| Orphan | A child row whose parent does not exist. |
| Package | A bundle of reusable code you install (pandas, dbt_utils). |
| pandas | Python library for working with tables of data. |
| Partition (window) | A group inside which a window function restarts. |
| Pipeline | The sequence of steps that moves and transforms data. |
| Primary key | The column that uniquely identifies each row. |
| Profile (dbt) | The saved connection settings dbt uses. |
| Query | A question written in SQL. |
| Reconciliation | Comparing counts or totals between two places to prove nothing was lost. |
| Regular expression | A text pattern, such as the email pattern in `stg_customers`. |
| Retry | Trying again after a failure. |
| Rollback | Cancel a transaction's changes. |
| Schema | A named folder of tables inside a database (also: the design of a database). |
| SCD | Slowly Changing Dimension: how a dimension handles changed values. Type 1 overwrites; Type 2 keeps history. |
| Seed | A small CSV loaded as a table by dbt. |
| Server-side cursor | The database sends rows in batches instead of all at once. |
| Source (dbt) | A raw table declared in `sources.yml`. |
| SQL injection | An attack where malicious text is slipped into a SQL command. We prevent it with name checks and parameters. |
| SQLAlchemy | Python toolkit for working with databases. |
| SSL mode | How strictly the connection must be encrypted. |
| Staging | The raw, typed copy of the source in our warehouse. |
| Star schema | Facts in the middle, dimensions around them. |
| Surrogate key | A key we generate, independent of the source ID. |
| Test (dbt) | A rule that fails if bad data exists. |
| Timestamp / TIMESTAMPTZ | Date and time; the second also stores the time zone. |
| Transaction | A group of statements that succeed or fail together. |
| Tuple | A fixed Python collection, written in round brackets. |
| Type hint | A note about what type a value should be (`x: str`). |
| Unit test | A small automatic check of one function. |
| Upsert | Insert, or update if the key already exists. |
| UTC | The universal time standard, used so times are comparable. |
| uuid | A randomly generated unique identifier. |
| Version control | Tracking changes to files over time (Git). |
| View | A saved query that behaves like a table. |
| Virtual environment | An isolated set of installed Python packages for one project. |
| Watermark | The newest `updated_at` already loaded, per table. |
| Whitelist | A list of the only values allowed. |
| Window function | A calculation across related rows that keeps every row. |
| YAML | A readable configuration file format using indentation. |
| `yield` | Gives back one value and pauses, instead of ending the function. |

