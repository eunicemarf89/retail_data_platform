"""LOAD: write rows into the WAREHOUSE staging schema.

Key ideas
- One transaction per table: either the whole table loads AND its watermark moves, or nothing does.
- Upsert (INSERT ... ON CONFLICT DO UPDATE): running twice never creates duplicates (idempotent).
- Full mode = delete + reload inside the same transaction (small tables).
"""
import logging
from datetime import datetime, timezone

from psycopg2.extras import execute_values
from sqlalchemy import text

from src.config import PROJECT_ROOT
from src.extract import extract_table
from src.sqlbuilders import TABLES, build_upsert_sql, max_timestamp, newest, to_datetime, to_rows

log = logging.getLogger(__name__)
DDL_FILE = PROJECT_ROOT / "sql" / "warehouse_ddl.sql"


def ensure_schema(wh_engine):
    """Create schemas, control tables and typed staging tables if they do not exist."""
    with wh_engine.begin() as conn:
        conn.exec_driver_sql(DDL_FILE.read_text(encoding="utf-8"))
    log.info("Warehouse schemas and tables are ready")


def get_watermark(conn, table):
    row = conn.execute(text("SELECT last_updated_at FROM pipeline.watermarks WHERE table_name = :t"),
                       {"t": table}).fetchone()
    return row[0] if row else None


def set_watermark(conn, table, ts):
    # GREATEST: a watermark may only move forward, never back.
    conn.execute(text(
        "INSERT INTO pipeline.watermarks (table_name, last_updated_at, updated_at) VALUES (:t, :ts, now()) "
        "ON CONFLICT (table_name) DO UPDATE SET "
        "last_updated_at = GREATEST(pipeline.watermarks.last_updated_at, EXCLUDED.last_updated_at), "
        "updated_at = now()"), {"t": table, "ts": ts})


def load_table(source_engine, wh_engine, table: str, chunk_size: int, force_full: bool = False,
               retries: int = 3, wait_seconds: int = 5) -> dict:
    pk_cols, default_mode = TABLES[table]
    mode = "full" if (force_full or default_mode == "full") else "incremental"
    started = datetime.now(timezone.utc)
    rows_read, newest_ts = 0, None

    with wh_engine.begin() as conn:                      # ONE transaction for this table
        watermark = None if mode == "full" else get_watermark(conn, table)
        if mode == "full":
            conn.execute(text(f"DELETE FROM staging.{table}"))     # table name is whitelisted (TABLES)
        cur = conn.connection.cursor()
        try:
            for chunk in extract_table(source_engine, table, pk_cols, watermark, chunk_size,
                                       retries, wait_seconds):
                if chunk.empty:
                    continue
                sql = build_upsert_sql("staging", table, list(chunk.columns), pk_cols)
                execute_values(cur, sql, to_rows(chunk), page_size=1000)
                rows_read += len(chunk)
                newest_ts = newest(newest_ts, max_timestamp(chunk))
                log.info("  %s: loaded %d rows so far", table, rows_read)
        finally:
            cur.close()
        if newest_ts is not None:
            set_watermark(conn, table, to_datetime(newest_ts))

    log.info("Finished %s (%s): %d rows", table, mode, rows_read)
    return {"table": table, "mode": mode, "rows_read": rows_read, "rows_loaded": rows_read, "started": started}
