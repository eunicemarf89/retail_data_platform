"""EXTRACT: read rows from the SOURCE database (read-only).

Why keyset pages: the source is a remote, shared Supabase pooler. One long streaming cursor can be
dropped half way ("server closed the connection unexpectedly"). Instead we ask for small separate
pages: WHERE key > last key seen ORDER BY key LIMIT n. A failed page is simply retried.
Why `updated_at >= watermark`: pick up new AND changed rows. We use >= (not >) so rows that share
the exact watermark timestamp are never missed; the loader's upsert makes the repeat harmless.
"""
import logging
import time
from typing import Iterator, Optional

import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from src.sqlbuilders import TABLES, build_page_sql, to_python

log = logging.getLogger(__name__)


def _fetch_page(source_engine, sql, params, retries, wait_seconds):
    """Run one page query; on a dropped connection, reconnect and retry."""
    for attempt in range(1, retries + 1):
        try:
            with source_engine.connect() as conn:
                return pd.read_sql(text(sql), conn, params=params)
        except OperationalError as exc:
            reason = str(exc).splitlines()[0] if str(exc) else "unknown error"
            log.warning("Page read failed, attempt %d of %d: %s", attempt, retries, reason)
            source_engine.dispose()                      # throw away dead pooled connections
            if attempt == retries:
                raise
            time.sleep(wait_seconds)


def extract_table(source_engine, table: str, pk_cols: list, watermark: Optional[object],
                  chunk_size: int, retries: int = 3, wait_seconds: int = 5) -> Iterator[pd.DataFrame]:
    if table not in TABLES:
        raise ValueError(f"Unknown table {table!r}")
    if len(pk_cols) != 1:
        raise ValueError("keyset paging needs a single-column primary key")
    pk = pk_cols[0]
    log.info("Extracting shop.%s (%s)", table,
             "everything" if watermark is None else f"changed since {watermark}")
    last_key = None
    while True:
        params = {"n": chunk_size}
        if watermark is not None:
            params["wm"] = watermark
        if last_key is not None:
            params["last"] = last_key
        sql = build_page_sql("shop", table, pk, watermark is not None, last_key is not None)
        page = _fetch_page(source_engine, sql, params, retries, wait_seconds)
        if page.empty:
            break
        yield page
        last_key = to_python(page[pk].iloc[-1])
        if len(page) < chunk_size:                       # a short page is the last page
            break
