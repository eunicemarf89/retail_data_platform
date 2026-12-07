"""Write run history into pipeline.run_log and pipeline.run_table_log (in the WAREHOUSE).

Why: you can prove what ran, when, how many rows moved, and why something failed.
"""
from sqlalchemy import text


def start_run(wh_engine, run_id: str, mode: str):
    with wh_engine.begin() as conn:
        conn.execute(text("INSERT INTO pipeline.run_log (run_id, status, mode) VALUES (:r, 'running', :m)"),
                     {"r": run_id, "m": mode})


def finish_run(wh_engine, run_id: str, status: str, error: str = None):
    with wh_engine.begin() as conn:
        conn.execute(text("UPDATE pipeline.run_log SET finished_at = now(), status = :s, error_message = :e "
                          "WHERE run_id = :r"), {"s": status, "e": error, "r": run_id})


def log_table(wh_engine, run_id: str, table: str, mode: str, rows_read: int, rows_loaded: int,
              status: str, started_at, error: str = None):
    with wh_engine.begin() as conn:
        conn.execute(text(
            "INSERT INTO pipeline.run_table_log (run_id, table_name, load_mode, rows_read, rows_loaded, "
            "status, error_message, started_at, finished_at) "
            "VALUES (:r, :t, :m, :rr, :rl, :s, :e, :st, now())"),
            {"r": run_id, "t": table, "m": mode, "rr": rows_read, "rl": rows_loaded,
             "s": status, "e": error, "st": started_at})
