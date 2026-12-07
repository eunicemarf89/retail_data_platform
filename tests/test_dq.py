"""Offline test of the data quality engine.

A tiny synthetic 'shop' database is built in SQLite with a KNOWN number of each defect.
The engine must find exactly those counts. (The real run uses PostgreSQL; the SQL is portable.)
Run:  python -m unittest discover -s tests -v
"""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.dq_checks import CHECKS
from src.dq_report import collect, render_docx, render_markdown, summarise_dbt, takeaways


def build_db():
    con = sqlite3.connect(":memory:")
    for schema in ("shop", "staging", "analytics", "dbt_staging", "pipeline"):
        con.execute(f"ATTACH DATABASE ':memory:' AS {schema}")
    ts = "created_at TEXT, updated_at TEXT"
    con.executescript(f"""
    CREATE TABLE shop.categories (category_id INT, category_name TEXT, description TEXT, {ts});
    CREATE TABLE shop.customers (customer_id INT, first_name TEXT, last_name TEXT, email TEXT, phone TEXT, signup_date TEXT, is_active INT, {ts});
    CREATE TABLE shop.addresses (address_id INT, customer_id INT, address_type TEXT, address_line TEXT, city TEXT, state TEXT, country TEXT, postal_code TEXT, is_default INT, {ts});
    CREATE TABLE shop.products (product_id INT, category_id INT, sku TEXT, product_name TEXT, unit_price REAL, cost_price REAL, is_active INT, {ts});
    CREATE TABLE shop.orders (order_id INT, customer_id INT, shipping_address_id INT, order_date TEXT, status TEXT, total_amount REAL, {ts});
    CREATE TABLE shop.order_items (order_item_id INT, order_id INT, product_id INT, quantity INT, unit_price REAL, discount_pct REAL, {ts});
    CREATE TABLE shop.payments (payment_id INT, order_id INT, payment_method TEXT, payment_status TEXT, amount REAL, transaction_ref TEXT, paid_at TEXT, {ts});
    """)
    T0, T1 = "2026-01-01", "2026-01-05"
    con.executemany("INSERT INTO shop.categories VALUES (?,?,?,?,?)", [(1, "Tech", None, T0, T0)])
    con.executemany("INSERT INTO shop.customers VALUES (?,?,?,?,?,?,?,?,?)", [
        (1, "Ada", "A", "a@x.com", None, "2025-01-01", 1, T0, T0),
        (2, "Bola", "B", "A@X.COM ", None, "2025-01-01", 1, T0, T0),
        (3, "Chi", "C", None, None, "2025-01-01", 1, T0, T0),
        (4, "Dayo", "D", "bad email", None, "2025-01-01", 1, T0, T0),
        (5, " Ama", "E", "e@x.com", None, "2025-01-01", 1, T0, T0),
        (6, "Fola", "F", "f@x.com", None, None, 1, T0, T0)])
    con.executemany("INSERT INTO shop.addresses VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
        (1, 1, "home", "x", "Ikeja", "Lagos", "Nigeria", None, 1, T0, T0),
        (2, 1, "work", "x", "Ikeja", "lagos ", "Nigeria", None, 0, T0, T0),
        (3, 2, "home", "x", "Abuja", "Abuja", "nigeria", None, 1, T0, T0),
        (4, 3, "home", "x", "", "Abuja", "Nigeria", None, 1, T0, T0),
        (5, 99, "home", "x", "Lagos", None, "Nigeria", None, 1, T0, T0)])
    con.executemany("INSERT INTO shop.products VALUES (?,?,?,?,?,?,?,?,?)", [
        (1, 1, "S1", "A", 10, 5, 1, T0, T0), (2, 1, "s1 ", "B", -5, 3, 1, T0, T0),
        (3, None, "S3", "C", 10, 20, 1, T0, T0), (4, 9, "S4", "D", 8, 2, 1, T0, T0)])
    con.executemany("INSERT INTO shop.orders VALUES (?,?,?,?,?,?,?,?)", [
        (101, 1, 1, "2026-01-01", "Completed", 100, T0, T1),
        (102, 2, 3, "2026-01-02", "completed ", 50, T0, T1),
        (103, 99, None, "2026-01-03", "canceled", 20, T0, T0),
        (104, 1, 77, "2026-01-04", None, None, T0, T0),
        (105, 3, 4, "2026-01-05", "Completed", -5, T0, T0),
        (106, 1, 1, "2026-01-05", "Shipped", 10, T0, T0)])
    con.executemany("INSERT INTO shop.order_items VALUES (?,?,?,?,?,?,?,?)", [
        (1, 101, 1, 2, 10.0, 0.10, T0, T0), (2, 102, 1, -1, 10.0, 0.0, T0, T0),
        (3, 102, 3, 1, -4.0, 0.0, T0, T0), (4, 105, 1, 1, 50.0, 15, T0, T0),
        (5, 999, 1, 1, 10.0, 0.0, T0, T0), (6, 106, 77, 1, 10.0, 0.0, T0, T0),
        (7, 101, 1, 1, 5.0, 150, T0, T0)])
    con.executemany("INSERT INTO shop.payments VALUES (?,?,?,?,?,?,?,?,?)", [
        (1, 101, "Card", "Success", 100, "r1", "2025-12-31", T0, T0),
        (2, 101, "card ", "success", None, "r2", "2026-01-02", T0, T0),
        (3, 102, "MoMo", "failed", -5, "r3", "2026-01-03", T0, T0),
        (4, 555, "Card", "Success", 10, "r4", "2026-01-03", T0, T0),
        (5, 106, "Card", "Success", 10, "r5", "2026-01-10", T0, T0)])
    # warehouse side
    for t, n in [("categories", 1), ("customers", 6), ("addresses", 5), ("products", 4),
                 ("orders", 5), ("order_items", 7), ("payments", 5)]:          # orders deliberately short by 1
        con.execute(f"CREATE TABLE staging.{t} (x INT)")
        con.executemany(f"INSERT INTO staging.{t} VALUES (?)", [(i,) for i in range(n)])
    con.execute("CREATE TABLE analytics.fact_order_items (x INT)")
    con.executemany("INSERT INTO analytics.fact_order_items VALUES (?)", [(i,) for i in range(2)])
    con.execute("CREATE TABLE analytics.fact_payments (x INT)")
    con.execute("CREATE TABLE dbt_staging.stg_order_items (order_id INT, is_valid_line INT)")
    con.executemany("INSERT INTO dbt_staging.stg_order_items VALUES (?,?)", [(101, 1), (101, 1), (102, 0)])
    con.execute("CREATE TABLE dbt_staging.stg_orders (order_id INT)")
    con.executemany("INSERT INTO dbt_staging.stg_orders VALUES (?)", [(101,), (102,)])
    con.execute("CREATE TABLE pipeline.run_log (run_id TEXT, started_at TEXT, finished_at TEXT, status TEXT, mode TEXT, error_message TEXT)")
    con.execute("INSERT INTO pipeline.run_log VALUES ('abc','2026-12-05 10:00:00','2026-12-05 10:01:00','success','normal',NULL)")
    con.execute("CREATE TABLE pipeline.watermarks (table_name TEXT, last_updated_at TEXT, updated_at TEXT)")
    con.execute("INSERT INTO pipeline.watermarks VALUES ('orders','2026-01-05','x')")
    return con


EXPECTED = {
    "C01": 1, "C02": 1, "C03": 1, "C04": 2, "C05": 1, "C06": 1, "C07": 3, "C08": 3,
    "A01": 1, "A02": 1, "A03": 0, "A04": 2, "A05": 1,
    "P01": 2, "P02": 1, "P03": 2, "P04": 2,
    "O01": 1, "O02": 1, "O03": 2, "O04": 1, "O05": 1, "O06": 1, "O07": 2, "O08": 3, "O09": 2,
    "I01": 1, "I02": 1, "I03": 1, "I04": 2, "I05": 1, "I06": 1, "I07": 3,
    "Y01": 1, "Y02": 1, "Y03": 1, "Y04": 2, "Y05": 1,
}


class TestEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = build_db()
        run = lambda sql: cls.con.execute(sql).fetchall()
        cls.tmp = tempfile.TemporaryDirectory()
        rr = Path(cls.tmp.name) / "run_results.json"
        rr.write_text(json.dumps({"metadata": {"generated_at": "2026-12-05T15:40:00Z"}, "results": [
            {"unique_id": "model.retail_dw.a", "status": "success"},
            {"unique_id": "test.retail_dw.t1", "status": "pass"},
            {"unique_id": "test.retail_dw.t2", "status": "pass"},
            {"unique_id": "test.retail_dw.t3", "status": "warn"}]}))
        cls.data = collect(run, run, rr)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_check_has_an_expected_value(self):
        self.assertEqual({c["id"] for c in CHECKS}, set(EXPECTED))

    def test_all_counts_are_exact(self):
        got = {c["id"]: c["result"] for c in self.data["checks"]}
        for key, want in EXPECTED.items():
            self.assertEqual(got[key], want, f"check {key}")

    def test_no_check_errors(self):
        self.assertEqual(self.data["errors"], [])

    def test_overview_and_reconciliation(self):
        self.assertEqual({o["table"]: o["rows"] for o in self.data["overview"]}["orders"], 6)
        recon = {r["table"]: r for r in self.data["recon"]}
        self.assertTrue(recon["customers"]["match"])
        self.assertFalse(recon["orders"]["match"])

    def test_fact_numbers(self):
        f = self.data["fact"]
        self.assertEqual((f["fact_order_items"], f["fact_payments"], f["valid_items"], f["invalid_items"]), (2, 0, 2, 1))

    def test_dbt_summary(self):
        self.assertEqual(self.data["dbt"]["tests"], {"pass": 2, "warn": 1})
        self.assertIsNone(summarise_dbt("/no/such/file.json"))

    def test_markdown(self):
        md = render_markdown(self.data)
        for text in ("# Data Quality Report", "Michael Kpikpitse", "Eunice Maafia Marfo", "did not contribute",
                     "| C04 |", "Value distributions", "Reconciliation",
                     "Operational issues", "server closed the connection", "ReadTimeoutError", "No module named"):
            self.assertIn(text, md)

    def test_docx(self):
        from docx import Document
        path = Path(self.tmp.name) / "r.docx"
        render_docx(self.data, path)
        doc = Document(path)
        self.assertGreaterEqual(len(doc.tables), 6)
        text = "\n".join(p.text for p in doc.paragraphs)
        self.assertIn("Michael Kpikpitse", text)
        self.assertIn("Data Quality Report", text)
        self.assertIn("Operational issues", text)

    def test_takeaways_warn_when_fact_is_empty(self):
        data = dict(self.data, fact=dict(self.data["fact"], fact_order_items=0))
        self.assertTrue(any("EMPTY" in t for t in takeaways(data)))


if __name__ == "__main__":
    unittest.main()
