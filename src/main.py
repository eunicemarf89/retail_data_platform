"""Pipeline entry point.

Run:   python -m src.main              (normal: incremental where possible)
       python -m src.main --full       (reload everything)
       python -m src.main --tables orders,payments
Exit code 0 = success, 1 = failure.
"""
import argparse
import logging
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):                         # allow `python src/main.py` too
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import runlog
from src.config import load_settings
from src.db import connect_with_retries
from src.load import ensure_schema, load_table
from src.logger import setup_logging
from src.sqlbuilders import TABLES

log = logging.getLogger("pipeline")
ORDER = ["categories", "customers", "addresses", "products", "orders", "order_items", "payments"]


def parse_args(argv):
    p = argparse.ArgumentParser(description="Retail data platform: extract and load")
    p.add_argument("--full", action="store_true", help="ignore watermarks and reload every table")
    p.add_argument("--tables", help="comma-separated subset, e.g. orders,payments")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    run_id = uuid.uuid4().hex[:8]
    log_path = setup_logging(run_id)
    log.info("Run %s starting. Log file: %s", run_id, log_path)

    tables = ORDER if not args.tables else [t.strip() for t in args.tables.split(",")]
    unknown = [t for t in tables if t not in TABLES]
    if unknown:
        log.error("Unknown table(s): %s", unknown)
        return 1

    try:
        cfg = load_settings()
        wh = connect_with_retries(cfg.warehouse, "warehouse", cfg.max_retries, cfg.retry_wait_seconds)
    except Exception as exc:                          # cannot even record the run
        log.error("Cannot start: %s", exc)
        return 1

    ensure_schema(wh)
    runlog.start_run(wh, run_id, "full" if args.full else "normal")
    try:
        source = connect_with_retries(cfg.source, "source", cfg.max_retries, cfg.retry_wait_seconds)
    except Exception as exc:
        log.error("Source database unreachable: %s", exc)
        runlog.finish_run(wh, run_id, "failed", f"source connection failed: {str(exc).splitlines()[0]}")
        return 1

    total = 0
    for table in tables:
        started = datetime.now(timezone.utc)
        try:
            stats = load_table(source, wh, table, cfg.chunk_size, force_full=args.full,
                               retries=cfg.max_retries, wait_seconds=cfg.retry_wait_seconds)
            runlog.log_table(wh, run_id, table, stats["mode"], stats["rows_read"], stats["rows_loaded"],
                             "success", stats["started"])
            total += stats["rows_loaded"]
        except Exception as exc:
            log.exception("Table %s failed; its transaction was rolled back", table)
            runlog.log_table(wh, run_id, table, "unknown", 0, 0, "failed", started, str(exc).splitlines()[0])
            runlog.finish_run(wh, run_id, "failed", f"{table}: {str(exc).splitlines()[0]}")
            return 1

    runlog.finish_run(wh, run_id, "success")
    log.info("Run %s finished successfully. Rows loaded: %d", run_id, total)
    source.dispose()
    wh.dispose()
    return 0


if __name__ == "__main__":
    sys.exit(main())
