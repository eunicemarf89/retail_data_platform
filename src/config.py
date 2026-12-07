"""Load settings from the .env file.

Why this file exists: credentials must never be written inside code or Git.
Every other file asks this one for its settings.
"""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class DBConfig:
    host: str
    port: int
    name: str
    user: str
    password: str
    sslmode: str


@dataclass(frozen=True)
class Settings:
    source: DBConfig
    warehouse: DBConfig
    chunk_size: int
    max_retries: int
    retry_wait_seconds: int


def _need(var: str) -> str:
    value = os.environ.get(var, "").strip()
    if not value:
        raise RuntimeError(f"Missing setting {var}. Fill it in your .env file.")
    return value


def _db(prefix: str) -> DBConfig:
    return DBConfig(
        host=_need(f"{prefix}_DB_HOST"),
        port=int(os.environ.get(f"{prefix}_DB_PORT", "5432")),
        name=_need(f"{prefix}_DB_NAME"),
        user=_need(f"{prefix}_DB_USER"),
        password=os.environ.get(f"{prefix}_DB_PASSWORD", ""),
        sslmode=os.environ.get(f"{prefix}_DB_SSLMODE", "prefer"),
    )


def load_settings() -> Settings:
    return Settings(
        source=_db("SOURCE"),
        warehouse=_db("WAREHOUSE"),
        chunk_size=int(os.environ.get("EXTRACT_CHUNK_SIZE", "1000")),
        max_retries=int(os.environ.get("MAX_RETRIES", "3")),
        retry_wait_seconds=int(os.environ.get("RETRY_WAIT_SECONDS", "5")),
    )
