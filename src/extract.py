"""EXTRACT: read rows from the SOURCE database (read-only).

Why chunks: order_items is the biggest table. Reading it in pieces keeps memory small.
Why `updated_at >= watermark`: pick up new AND changed rows. We use >= (not >) so rows that
share the exact watermark timestamp are never missed; the loader's upsert makes the repeat harmless.
"""
import logging
from typing import Iterator, Optional

import pandas as pd
from sqlalchemy import text

from src.sqlbuilders import TABLES, check_identifier

log = logging.getLogger(__name__)


def extract_table(source_engine, table: str, pk_cols: list, watermark: Optional[object],
                  chunk_size: int) -> Iterator[pd.DataFrame]:
    if table not in TABLES:
        raise ValueError(f"Unknown table {table!r}")
    check_identifier(table)
    order_by = ", ".join(check_identifier(c) for c in pk_cols)
    sql = f"SELECT * FROM shop.{table}"
    params = {}
    if watermark is not None:
        sql += " WHERE updated_at >= :wm"
        params["wm"] = watermark
    sql += f" ORDER BY {order_by}"
    log.info("Extracting shop.%s (%s)", table,
             "everything" if watermark is None else f"changed since {watermark}")
    with source_engine.connect() as conn:
        conn = conn.execution_options(stream_results=True)   # server-side cursor: no huge memory spike
        for chunk in pd.read_sql(text(sql), conn, params=params, chunksize=chunk_size):
            yield chunk
