"""Database connections with retries.

Why: networks fail. A pipeline should retry a few times before giving up,
and it should always build the connection URL safely (passwords may contain @ or #).
"""
import logging
import time

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError

log = logging.getLogger(__name__)


def make_engine(cfg):
    url = URL.create(
        "postgresql+psycopg2",
        username=cfg.user, password=cfg.password,
        host=cfg.host, port=cfg.port, database=cfg.name,
    )
    return create_engine(
        url, pool_size=1, max_overflow=0, pool_pre_ping=True,
        connect_args={"connect_timeout": 15, "sslmode": cfg.sslmode},
    )


def connect_with_retries(cfg, label, retries, wait_seconds):
    """Return a working engine, or raise after `retries` failed attempts."""
    engine = make_engine(cfg)
    for attempt in range(1, retries + 1):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            log.info("Connected to %s database (attempt %d)", label, attempt)
            return engine
        except OperationalError as exc:
            reason = str(exc).splitlines()[0] if str(exc) else "unknown error"
            log.warning("%s connection failed, attempt %d of %d: %s", label, attempt, retries, reason)
            if attempt == retries:
                engine.dispose()
                raise
            time.sleep(wait_seconds)
