"""Step 0 of the project: prove you can connect and read. Run: python scripts/check_connection.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text
from src.config import load_settings
from src.db import make_engine

cfg = load_settings()
src = make_engine(cfg.source)
with src.connect() as conn:
    print("SOURCE ok. shop.customers rows:", conn.execute(text("select count(*) from shop.customers")).scalar())
wh = make_engine(cfg.warehouse)
with wh.connect() as conn:
    print("WAREHOUSE ok. Server version:", conn.execute(text("show server_version")).scalar())
