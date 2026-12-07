"""Generate the Data Quality Report from YOUR live data.

Run from the project root, after the pipeline and dbt have run:
    python scripts/generate_dq_report.py
It runs every check in src/dq_checks.py against the source (read-only), reads the warehouse and dbt's
run_results.json, and writes docs/data_quality_report.md and docs/data_quality_report.docx.
Run it again whenever the data or the models change.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from src.config import PROJECT_ROOT, load_settings
from src.db import make_engine
from src.dq_report import collect, render_docx, render_markdown, takeaways


def runner(engine):
    def run(sql):
        with engine.connect() as conn:
            return conn.execute(text(sql)).fetchall()
    return run


def main():
    cfg = load_settings()
    source, warehouse = make_engine(cfg.source), make_engine(cfg.warehouse)
    data = collect(runner(source), runner(warehouse), PROJECT_ROOT / "dbt_project" / "target" / "run_results.json")
    docs = PROJECT_ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "data_quality_report.md").write_text(render_markdown(data), encoding="utf-8")
    render_docx(data, docs / "data_quality_report.docx")
    print("Wrote docs/data_quality_report.md and docs/data_quality_report.docx")
    if data["errors"]:
        print("Some checks could not run:")
        for e in data["errors"]:
            print("  -", e)
    for line in takeaways(data):
        print("*", line)


if __name__ == "__main__":
    main()
