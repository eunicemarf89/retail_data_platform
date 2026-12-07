"""Pure helper functions (no database needed), so they can be unit tested.

Why separate: we can prove the SQL text and data cleaning are right
without connecting to anything.
"""
import re

import pandas as pd

TABLES = {
    # table: (primary key columns, load mode)
    "categories": (["category_id"], "full"),
    "products": (["product_id"], "full"),
    "customers": (["customer_id"], "incremental"),
    "addresses": (["address_id"], "incremental"),
    "orders": (["order_id"], "incremental"),
    "order_items": (["order_item_id"], "incremental"),
    "payments": (["payment_id"], "incremental"),
}

_IDENT = re.compile(r"^[a-z_][a-z0-9_]*$")


def check_identifier(name: str) -> str:
    """Only allow plain lowercase names, so we never paste unsafe text into SQL."""
    if not _IDENT.match(name):
        raise ValueError(f"Unsafe SQL identifier: {name!r}")
    return name


def build_upsert_sql(schema: str, table: str, columns: list, pk_cols: list) -> str:
    """INSERT ... ON CONFLICT DO UPDATE: makes loads idempotent (no duplicates).
    The single %s is filled with many rows at once by psycopg2 execute_values."""
    check_identifier(schema)
    check_identifier(table)
    cols = [check_identifier(c) for c in columns]
    pks = [check_identifier(c) for c in pk_cols]
    missing = [c for c in pks if c not in cols]
    if missing:
        raise ValueError(f"Primary key column(s) missing from data: {missing}")
    updates = [f"{c} = EXCLUDED.{c}" for c in cols if c not in pks]
    updates.append("_loaded_at = now()")
    return (
        f"INSERT INTO {schema}.{table} ({', '.join(cols)}) "
        f"VALUES %s "
        f"ON CONFLICT ({', '.join(pks)}) DO UPDATE SET {', '.join(updates)}"
    )


def to_rows(df: pd.DataFrame) -> list:
    """DataFrame -> list of tuples, turning NaN/NaT into None (SQL NULL)."""
    clean = df.astype(object).where(df.notna(), None)
    return [tuple(r) for r in clean.itertuples(index=False, name=None)]


def max_timestamp(df: pd.DataFrame, column: str = "updated_at"):
    """Largest updated_at in a chunk, or None if empty / all null."""
    if column not in df.columns or df.empty:
        return None
    value = df[column].max()
    return None if pd.isna(value) else value


def newest(a, b):
    """Return the later of two timestamps, ignoring None."""
    if a is None:
        return b
    if b is None:
        return a
    return max(a, b)


def to_datetime(ts):
    """pandas Timestamp -> plain datetime (what psycopg2 expects); leaves datetimes alone."""
    return ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts


def build_page_sql(schema: str, table: str, pk: str, has_watermark: bool, has_last: bool) -> str:
    """One page of a keyset-paginated read: short query, ordered by the key, LIMIT :n.

    Keyset paging (WHERE key > last key seen) is safe for remote databases: every page is a
    small, separate query, so no long-lived cursor can be dropped by a pooler or a timeout.
    """
    check_identifier(schema)
    check_identifier(table)
    check_identifier(pk)
    conditions = []
    if has_watermark:
        conditions.append("updated_at >= :wm")
    if has_last:
        conditions.append(f"{pk} > :last")
    where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
    return f"SELECT * FROM {schema}.{table}{where} ORDER BY {pk} LIMIT :n"


def to_python(value):
    """numpy number -> plain Python number (psycopg2 cannot send numpy.int64)."""
    return value.item() if hasattr(value, "item") else value
