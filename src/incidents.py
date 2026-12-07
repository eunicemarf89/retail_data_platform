"""The operational incidents met while running the project (5 December 2026), taken from the
terminal screenshots. They are reported in the Data Quality Report (section 10) and explained in the
Master Guide (Book 2, Part 15). Each one says what was seen, why it happened, and how it was fixed.
"""

NOTE = ("The work was done over a poor internet connection. That is the most likely cause of the download "
        "time-outs and of the dropped database connection below, and it is why the pipeline now reads in "
        "short, retried pages. Times are from the screenshots (5 December 2026).")

INCIDENTS = [
    dict(id="E1", when="08:29", where="Terminal (PostgreSQL)",
         symptom='`psql postgres "CREATE DATABASE retail_dw;"` did not create the database',
         cause="The SQL text was passed to psql as if it were a database name; psql needs the -c option.",
         fix="Created retail_dw in pgAdmin (right-click Databases, Create), or: psql -U postgres -c \"CREATE DATABASE retail_dw;\".",
         lesson="Run SQL in pgAdmin, or use psql -c."),
    dict(id="E2", when="09:39, 09:44", where="pip install -r requirements.txt",
         symptom="ReadTimeoutError: HTTPSConnectionPool(host='files.pythonhosted.org'): Read timed out",
         cause="Slow, unstable internet while downloading packages.",
         fix="pip install --default-timeout=300 -r requirements.txt, repeated until it finished (09:53).",
         lesson="Use a longer timeout on a poor connection; already-downloaded files are reused."),
    dict(id="E3", when="10:00", where="VS Code (Run button)",
         symptom="ConnectionRefusedError: [WinError 10061] ... debugpy launcher",
         cause="The file was started with VS Code's debugger, which could not attach. Not a project error.",
         fix="Run from the terminal: python -m src.main (do not use the Run/Debug button).",
         lesson="Always run the pipeline from the terminal, in the project root."),
    dict(id="E4", when="10:16 to 10:27", where="git push",
         symptom='fatal: repository "https://github.com/" not found; Could not resolve host: github.comeunicemarf89',
         cause="The remote address was typed incompletely (the user/repository part and the slash were missing).",
         fix="git remote set-url origin https://github.com/eunicemarf89/retail_data_platform.git, then git push -u origin main (the push succeeded at 10:27 after browser sign-in).",
         lesson="Check the address with git remote -v. Avoid --force once other people push to the repository."),
    dict(id="E5", when="10:16 onward", where="git add / commit",
         symptom="warning: LF will be replaced by CRLF the next time Git touches it",
         cause="Windows line-ending notice.",
         fix="Harmless; optional: git config core.autocrlf true.",
         lesson="A warning, not an error."),
    dict(id="E6", when="11:44", where="python -m src.main (loading orders)",
         symptom="psycopg2.OperationalError: server closed the connection unexpectedly (after 1,500 orders rows)",
         cause="The remote source connection was dropped during one long read; the unstable internet made this likely.",
         fix="The orders transaction was rolled back, so nothing partial was kept. The extractor now reads short pages, retries a failed page with a fresh connection, and the default page size is 1,000.",
         lesson="On a poor connection raise MAX_RETRIES and RETRY_WAIT_SECONDS, lower EXTRACT_CHUNK_SIZE, and simply run again."),
    dict(id="E7", when="12:18, 15:30", where="python -m src.main",
         symptom="ModuleNotFoundError: No module named 'src'",
         cause="The command was run from the dbt_project folder, then from the folder above the project, not from the project root.",
         fix="cd to the folder that contains src, sql and README.md, then run it again.",
         lesson="Run all python commands from the project root."),
    dict(id="E8", when="15:39", where="dbt",
         symptom="MissingArgumentsPropertyInGenericTestDeprecation warning (relationships tests); dbt version 1.13.0-b1",
         cause="A pre-release dbt version prefers test settings under an 'arguments' property.",
         fix="Warning only: all models and tests still ran. Optionally move to a stable dbt release.",
         lesson="Read warnings, but they are not failures."),
    dict(id="E9", when="15:39 to 15:41", where="dbt run / dbt test",
         symptom="fact_order_items built with SELECT 0 (zero rows) while all 52 tests passed",
         cause="Orders and order_items had not been loaded (E6), so there was nothing to put in the fact; tests on empty tables pass vacuously. Also, an incremental model whose table already exists but is empty could never fill.",
         fix="Reload all tables, then dbt run. The model now treats an empty table as 'load everything', and the new test assert_fact_not_empty fails when a fact table is empty.",
         lesson="Always check row counts, not only test colours."),
    dict(id="E10", when="15:53", where="VS Code (warehouse_ddl.sql)",
         symptom="Red errors such as 'Incorrect syntax near staging. Expecting (' in the SQL file",
         cause="The SQL Server (MSSQL) extension was checking a PostgreSQL file as if it were T-SQL: a false alarm.",
         fix="Ignore them, or set the file's language mode to PostgreSQL. The SQL ran correctly in pgAdmin.",
         lesson="Run PostgreSQL scripts in pgAdmin or psql."),
    dict(id="E11", when="16:28, 17:42", where="Browser (dbt docs)",
         symptom="localhost:8080 failed to load (ERR_TIMED_OUT) when the address was sent to a web search",
         cause="The address was typed into a search box, and the docs server must be running first.",
         fix="dbt docs generate, then dbt docs serve, and open http://localhost:8080 in the address bar (it worked at 17:42).",
         lesson="Start the docs server first; type the address in the address bar."),
]


def as_rows():
    return [[i["id"], i["when"], i["where"], i["symptom"], i["cause"], i["fix"], i["lesson"]] for i in INCIDENTS]
