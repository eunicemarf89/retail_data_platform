"""One log file per run, in logs/, plus the console.

Why: a good log lets you understand a failed run without re-running it.
"""
import logging
import sys
from datetime import datetime, timezone

from src.config import PROJECT_ROOT


def setup_logging(run_id: str) -> str:
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = log_dir / f"run_{stamp}_{run_id}.log"

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(path, encoding="utf-8")):
        handler.setFormatter(fmt)
        root.addHandler(handler)
    return str(path)
