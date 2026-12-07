"""Unit tests for the pure helper functions. Run:  python -m unittest discover -s tests -v
No database needed. These prove the SQL text and the data-cleaning logic are right.
"""
import unittest
from datetime import datetime, timezone

import pandas as pd

import numpy as np

from src.sqlbuilders import (TABLES, build_page_sql, build_upsert_sql, check_identifier, max_timestamp,
                             newest, to_datetime, to_python, to_rows)


class TestIdentifiers(unittest.TestCase):
    def test_accepts_plain_names(self):
        self.assertEqual(check_identifier("order_items"), "order_items")

    def test_rejects_unsafe_names(self):
        for bad in ["orders; DROP TABLE x", "Orders", "a-b", "", "1abc", 'a"b']:
            with self.assertRaises(ValueError):
                check_identifier(bad)


class TestUpsertSql(unittest.TestCase):
    def test_shape(self):
        sql = build_upsert_sql("staging", "orders", ["order_id", "status", "updated_at"], ["order_id"])
        self.assertEqual(
            sql,
            "INSERT INTO staging.orders (order_id, status, updated_at) VALUES %s "
            "ON CONFLICT (order_id) DO UPDATE SET status = EXCLUDED.status, "
            "updated_at = EXCLUDED.updated_at, _loaded_at = now()")

    def test_pk_never_updated(self):
        sql = build_upsert_sql("staging", "t", ["a", "b"], ["a"])
        self.assertNotIn("a = EXCLUDED.a", sql)

    def test_missing_pk_column_is_an_error(self):
        with self.assertRaises(ValueError):
            build_upsert_sql("staging", "t", ["b"], ["a"])

    def test_unsafe_column_is_rejected(self):
        with self.assertRaises(ValueError):
            build_upsert_sql("staging", "t", ["a", "b; drop"], ["a"])

    def test_every_table_has_a_pk(self):
        for table, (pk, mode) in TABLES.items():
            self.assertTrue(pk)
            self.assertIn(mode, ("full", "incremental"))


class TestRows(unittest.TestCase):
    def test_nan_and_nat_become_none(self):
        df = pd.DataFrame({"id": [1, 2], "x": [1.5, float("nan")],
                           "t": [pd.Timestamp("2026-01-01", tz="UTC"), pd.NaT]})
        rows = to_rows(df)
        self.assertEqual(rows[1][1], None)
        self.assertEqual(rows[1][2], None)
        self.assertEqual(rows[0][0], 1)
        self.assertIsInstance(rows[0][0], int)          # python int, not numpy int64

    def test_empty(self):
        self.assertEqual(to_rows(pd.DataFrame({"a": []})), [])


class TestWatermarkHelpers(unittest.TestCase):
    def test_max_timestamp(self):
        df = pd.DataFrame({"updated_at": pd.to_datetime(["2026-01-01", "2026-03-01", None], utc=True)})
        self.assertEqual(max_timestamp(df), pd.Timestamp("2026-03-01", tz="UTC"))

    def test_max_timestamp_empty_or_missing(self):
        self.assertIsNone(max_timestamp(pd.DataFrame({"updated_at": []})))
        self.assertIsNone(max_timestamp(pd.DataFrame({"x": [1]})))
        self.assertIsNone(max_timestamp(pd.DataFrame({"updated_at": [pd.NaT]})))

    def test_newest(self):
        self.assertEqual(newest(None, 5), 5)
        self.assertEqual(newest(5, None), 5)
        self.assertEqual(newest(3, 9), 9)
        self.assertIsNone(newest(None, None))

    def test_to_datetime(self):
        out = to_datetime(pd.Timestamp("2026-01-01", tz="UTC"))
        self.assertIsInstance(out, datetime)
        plain = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertIs(to_datetime(plain), plain)


class TestKeysetPaging(unittest.TestCase):
    def test_first_page_no_filters(self):
        self.assertEqual(build_page_sql("shop", "orders", "order_id", False, False),
                         "SELECT * FROM shop.orders ORDER BY order_id LIMIT :n")

    def test_watermark_and_last_key(self):
        self.assertEqual(
            build_page_sql("shop", "orders", "order_id", True, True),
            "SELECT * FROM shop.orders WHERE updated_at >= :wm AND order_id > :last ORDER BY order_id LIMIT :n")

    def test_only_last_key(self):
        self.assertIn("WHERE order_id > :last", build_page_sql("shop", "orders", "order_id", False, True))

    def test_unsafe_names_rejected(self):
        with self.assertRaises(ValueError):
            build_page_sql("shop", "orders; drop", "order_id", False, False)

    def test_numpy_numbers_become_python(self):
        value = to_python(np.int64(7))
        self.assertEqual(value, 7)
        self.assertIs(type(value), int)
        self.assertEqual(to_python("abc"), "abc")


if __name__ == "__main__":
    unittest.main()
