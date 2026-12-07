"""Collect data quality results and render the report as Markdown and Word.

Nothing in the report is typed by hand: every number comes from a query that was RUN against
your databases (or from dbt's own run_results.json). `run_source` and `run_warehouse` are
functions that take SQL text and return a list of rows; this keeps the module testable.
"""
import json
from datetime import datetime
from pathlib import Path

from src.dq_checks import CHECKS, LISTS, TABLES

AUTHORS = [
    ("Eunice Maafia Marfo", "Group 158 leader; built the project with Claude, and ran and tested it"),
    ("Michael Kpikpitse", "Group 31 leader; collaborated so that one GitHub link is submitted; "
                          "reviewed the work and ran it"),
]
STATEMENT = (
    "The other registered members of Group 158 did not contribute to this project. The project was built by "
    "Eunice Maafia Marfo, who used Claude (an AI assistant) for drafting, explanations and debugging, as "
    "permitted by the Incubator Hub announcement of 30 November 2026. She ran the pipeline, dbt and the "
    "tests, and she can explain every part of the work. Michael Kpikpitse, leader of Group 31, who could not "
    "work on the project on his own computer, collaborated with her so that one GitHub link is submitted; "
    "he reviewed the work and ran it."
)


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _safe(run, sql):
    """Run a query; return (rows, None) or (None, error text)."""
    try:
        return run(sql), None
    except Exception as exc:                              # a missing table etc.; report, do not crash
        return None, str(exc).splitlines()[0]


def summarise_dbt(path):
    """Count pass/warn/fail in dbt's run_results.json (written by `dbt test` or `dbt run`)."""
    path = Path(path)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    out = {"tests": {}, "models": {}, "invocation": data.get("metadata", {}).get("invocation_id", "")}
    for r in data.get("results", []):
        kind = "tests" if r["unique_id"].startswith("test.") else "models" if r["unique_id"].startswith("model.") else None
        if kind:
            out[kind][r["status"]] = out[kind].get(r["status"], 0) + 1
    out["generated_at"] = data.get("metadata", {}).get("generated_at", "")
    return out


def collect(run_source, run_warehouse, run_results_path=None):
    data = {"generated": datetime.now().strftime("%Y-%m-%d %H:%M"), "overview": [], "checks": [],
            "lists": [], "recon": [], "fact": {}, "runs": [], "watermarks": [], "dbt": None, "errors": []}

    for t in TABLES:
        rows, err = _safe(run_source, f"SELECT COUNT(*), MIN(updated_at), MAX(updated_at) FROM shop.{t}")
        if err:
            data["errors"].append(f"overview {t}: {err}")
            data["overview"].append(dict(table=t, rows=None, first=None, last=None))
        else:
            n, lo, hi = rows[0]
            data["overview"].append(dict(table=t, rows=_int(n), first=str(lo)[:19], last=str(hi)[:19]))

    for c in CHECKS:
        rows, err = _safe(run_source, c["count"])
        count = _int(rows[0][0]) if rows and not err else None
        total = None
        if c["total"] and not err:
            trows, terr = _safe(run_source, c["total"])
            total = _int(trows[0][0]) if trows and not terr else None
        if err:
            data["errors"].append(f"{c['id']}: {err}")
        data["checks"].append(dict(c, result=count, total_rows=total, error=err))

    for lst in LISTS:
        rows, err = _safe(run_source, lst["sql"])
        data["lists"].append(dict(title=lst["title"], cols=lst["cols"], rows=[[str(v) for v in r] for r in (rows or [])], error=err))

    for o in data["overview"]:
        rows, err = _safe(run_warehouse, f"SELECT COUNT(*) FROM staging.{o['table']}")
        staged = _int(rows[0][0]) if rows and not err else None
        data["recon"].append(dict(table=o["table"], source=o["rows"], staging=staged,
                                  match=(staged is not None and staged == o["rows"])))

    rows, err = _safe(run_warehouse, "SELECT COUNT(*) FROM analytics.fact_order_items")
    data["fact"]["fact_order_items"] = _int(rows[0][0]) if rows and not err else None
    rows, err = _safe(run_warehouse, "SELECT COUNT(*) FROM analytics.fact_payments")
    data["fact"]["fact_payments"] = _int(rows[0][0]) if rows and not err else None
    rows, err = _safe(run_warehouse,
                      "SELECT COUNT(*) FROM dbt_staging.stg_order_items i JOIN dbt_staging.stg_orders o "
                      "ON o.order_id = i.order_id WHERE i.is_valid_line")
    data["fact"]["valid_items"] = _int(rows[0][0]) if rows and not err else None
    rows, err = _safe(run_warehouse, "SELECT COUNT(*) FROM dbt_staging.stg_order_items WHERE NOT is_valid_line")
    data["fact"]["invalid_items"] = _int(rows[0][0]) if rows and not err else None

    rows, err = _safe(run_warehouse, "SELECT run_id, started_at, finished_at, status, COALESCE(error_message, '') "
                                     "FROM pipeline.run_log ORDER BY started_at DESC LIMIT 5")
    data["runs"] = [[str(v)[:19] if i in (1, 2) else str(v) for i, v in enumerate(r)] for r in (rows or [])]
    rows, err = _safe(run_warehouse, "SELECT table_name, last_updated_at FROM pipeline.watermarks ORDER BY table_name")
    data["watermarks"] = [[str(r[0]), str(r[1])[:19]] for r in (rows or [])]

    if run_results_path:
        data["dbt"] = summarise_dbt(run_results_path)
    return data


# ----------------------------------------------------------------- shared text helpers
def pct(count, total):
    if count is None or not total:
        return "n/a"
    return f"{100.0 * count / total:.2f}%"


def result_label(check):
    if check["result"] is None:
        return "not run"
    if check["kind"] == "info":
        return "Info"
    return "Found" if check["result"] > 0 else "None found"


def takeaways(data):
    lines = []
    problems = [c for c in data["checks"] if c["kind"] == "problem" and c["result"] is not None]
    found = sorted([c for c in problems if c["result"] > 0], key=lambda c: -(c["result"] or 0))
    clean = [c for c in problems if c["result"] == 0]
    lines.append(f"{len(problems)} defect checks were run: {len(found)} found something, {len(clean)} found nothing.")
    for c in found[:5]:
        share = pct(c["result"], c["total_rows"]) if c["unit"] == "rows" else f"{c['result']} {c['unit']}"
        lines.append(f"{c['title']} ({c['table']}.{c['column']}): {c['result']} ({share}). {c['treatment']}")
    f = data["fact"]
    if f.get("fact_order_items") == 0:
        lines.append("WARNING: analytics.fact_order_items is EMPTY. Run the pipeline successfully (all 7 tables), "
                     "then dbt run and dbt test, then generate this report again.")
    elif f.get("fact_order_items") is not None and f.get("valid_items") is not None:
        diff = f["valid_items"] - f["fact_order_items"]
        lines.append(f"The fact table holds {f['fact_order_items']} rows against {f['valid_items']} valid staged "
                     f"line items (difference {diff}).")
    bad = [r for r in data["recon"] if r["staging"] is not None and not r["match"]]
    if bad:
        lines.append("Staging counts differ from the source for: " + ", ".join(r["table"] for r in bad) + ".")
    return lines


# ----------------------------------------------------------------- Markdown
def _cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def render_markdown(data):
    L = []
    L += ["# Data Quality Report", "",
          "**Project:** Online Retail Data Platform | **Group:** 158 (Cohort 1) | "
          f"**Generated from live queries on:** {data['generated']}", ""]
    L += ["## Authors", ""]
    for name, role in AUTHORS:
        L.append(f"- **{name}**: {role}")
    L += ["", "## Contribution and AI-use statement", "", STATEMENT, ""]
    L += ["## 1. Scope and method", "",
          "- Source: Supabase PostgreSQL, schema `shop`, 7 tables, read-only user.",
          "- Method: every figure below was produced by running the SQL in `src/dq_checks.py` against the source "
          "(`python scripts/generate_dq_report.py`). Staging, fact and dbt figures come from the warehouse and "
          "from dbt's `run_results.json`.",
          "- Percentages are the count divided by the rows of the table concerned.", ""]
    L += ["## 2. Dataset overview", "", "| Table | Rows | First updated_at | Last updated_at |", "|---|---|---|---|"]
    for o in data["overview"]:
        L.append(f"| {o['table']} | {o['rows'] if o['rows'] is not None else 'n/a'} | {o['first'] or 'n/a'} | {o['last'] or 'n/a'} |")
    L += ["", "## 3. Findings", "",
          "| ID | Table.column | Check | Result | Count | % | Why it matters | How it was handled |",
          "|---|---|---|---|---|---|---|---|"]
    for c in data["checks"]:
        share = pct(c["result"], c["total_rows"]) if c["unit"] == "rows" else "-"
        count = "n/a" if c["result"] is None else c["result"]
        L.append(f"| {c['id']} | {_cell(c['table'] + '.' + c['column'])} | {_cell(c['title'])} | {result_label(c)} | "
                 f"{count} | {share} | {_cell(c['why'])} | {_cell(c['treatment'])} ({_cell(c['handled'])}) |")
    L += ["", "Counts for checks measured in *values* (spellings) show how many extra spellings exist, not rows.", ""]
    L += ["## 4. Value distributions", ""]
    for lst in data["lists"]:
        L += [f"**{lst['title']}**", ""]
        if lst["error"] or not lst["rows"]:
            L += ["(not available)", ""]
            continue
        L += ["| " + " | ".join(lst["cols"]) + " |", "|" + "---|" * len(lst["cols"])]
        for r in lst["rows"]:
            L.append("| " + " | ".join(_cell(v) for v in r) + " |")
        L.append("")
    L += ["## 5. Reconciliation: source, staging and fact", "",
          "| Table | Source rows | Staging rows | Match |", "|---|---|---|---|"]
    for r in data["recon"]:
        m = "n/a" if r["staging"] is None else ("yes" if r["match"] else "NO")
        L.append(f"| {r['table']} | {r['source'] if r['source'] is not None else 'n/a'} | "
                 f"{r['staging'] if r['staging'] is not None else 'n/a'} | {m} |")
    f = data["fact"]
    L += ["", "| Fact figure | Value |", "|---|---|",
          f"| analytics.fact_order_items rows | {f.get('fact_order_items', 'n/a')} |",
          f"| analytics.fact_payments rows | {f.get('fact_payments', 'n/a')} |",
          f"| valid staged line items with an order | {f.get('valid_items', 'n/a')} |",
          f"| invalid staged line items (excluded) | {f.get('invalid_items', 'n/a')} |", ""]
    L += ["## 6. Pipeline run history (last 5 runs)", ""]
    if data["runs"]:
        L += ["| Run | Started | Finished | Status | Error |", "|---|---|---|---|---|"]
        L += ["| " + " | ".join(_cell(v) for v in r) + " |" for r in data["runs"]]
    else:
        L.append("(pipeline.run_log not available)")
    L += ["", "## 7. dbt results", ""]
    d = data["dbt"]
    if d:
        L += [f"Read from `dbt_project/target/run_results.json` (generated {d.get('generated_at', '')[:19]}).", "",
              "| Kind | pass | warn | fail / error | skipped |", "|---|---|---|---|---|"]
        for kind in ("models", "tests"):
            s = d[kind]
            L.append(f"| {kind} | {s.get('pass', 0) + s.get('success', 0)} | {s.get('warn', 0)} | "
                     f"{s.get('fail', 0) + s.get('error', 0)} | {s.get('skipped', 0)} |")
    else:
        L.append("(no run_results.json found: run `dbt run` and `dbt test`, then generate again)")
    L += ["", "## 8. Key points", ""] + [f"- {t}" for t in takeaways(data)] + [""]
    L += ["## 9. Limitations", "",
          "- Dimensions keep only the current value (Type 1); history is not tracked.",
          "- Deleted source rows are not detected by incremental loading.",
          "- Revenue and payment-success definitions are set in `dbt_project/dbt_project.yml` and should match the "
          "status values listed in section 4.", ""]
    from src.incidents import INCIDENTS, NOTE
    L += ["## 10. Operational issues encountered and how they were resolved", "", NOTE, "",
          "| ID | Time | Where | What was seen | Cause | How it was fixed | Lesson |", "|---|---|---|---|---|---|---|"]
    for i in INCIDENTS:
        L.append("| " + " | ".join(_cell(i[k]) for k in ("id", "when", "where", "symptom", "cause", "fix", "lesson")) + " |")
    L.append("")
    if data["errors"]:
        L += ["## Check errors", ""] + [f"- {e}" for e in data["errors"]] + [""]
    return "\n".join(L)


# ----------------------------------------------------------------- Word
def render_docx(data, path):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt

    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(1.6))
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)

    def table(header, rows, size=8):
        t = doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        for i, h in enumerate(header):
            t.rows[0].cells[i].text = h
            for p in t.rows[0].cells[i].paragraphs:
                for r in p.runs:
                    r.bold = True
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].text = str(v)
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(size)
        doc.add_paragraph()

    doc.add_heading("Data Quality Report", 0)
    doc.add_paragraph(f"Project: Online Retail Data Platform | Group 158 (Cohort 1) | "
                      f"Generated from live queries on {data['generated']}")
    doc.add_heading("Authors", 1)
    for name, role in AUTHORS:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(name).bold = True
        p.add_run(f": {role}")
    doc.add_heading("Contribution and AI-use statement", 1)
    doc.add_paragraph(STATEMENT)
    doc.add_heading("1. Scope and method", 1)
    for s in ["Source: Supabase PostgreSQL, schema shop, 7 tables, read-only user.",
              "Every figure was produced by running the SQL in src/dq_checks.py against the source "
              "(scripts/generate_dq_report.py); staging, fact and dbt figures come from the warehouse and dbt's run_results.json.",
              "Percentages are the count divided by the rows of the table concerned."]:
        doc.add_paragraph(s, style="List Bullet")
    doc.add_heading("2. Dataset overview", 1)
    table(["Table", "Rows", "First updated_at", "Last updated_at"],
          [[o["table"], o["rows"] if o["rows"] is not None else "n/a", o["first"] or "n/a", o["last"] or "n/a"]
           for o in data["overview"]], 9)
    doc.add_heading("3. Findings", 1)
    rows = []
    for c in data["checks"]:
        share = pct(c["result"], c["total_rows"]) if c["unit"] == "rows" else "-"
        rows.append([c["id"], f"{c['table']}.{c['column']}", c["title"], result_label(c),
                     "n/a" if c["result"] is None else c["result"], share, c["why"],
                     f"{c['treatment']} ({c['handled']})"])
    table(["ID", "Table.column", "Check", "Result", "Count", "%", "Why it matters", "How it was handled"], rows, 7.5)
    doc.add_paragraph("Counts for checks measured in values (spellings) show how many extra spellings exist, not rows.")
    doc.add_heading("4. Value distributions", 1)
    for lst in data["lists"]:
        doc.add_paragraph(lst["title"]).runs[0].bold = True
        if lst["error"] or not lst["rows"]:
            doc.add_paragraph("(not available)")
        else:
            table(lst["cols"], lst["rows"], 9)
    doc.add_heading("5. Reconciliation: source, staging and fact", 1)
    table(["Table", "Source rows", "Staging rows", "Match"],
          [[r["table"], r["source"] if r["source"] is not None else "n/a",
            r["staging"] if r["staging"] is not None else "n/a",
            "n/a" if r["staging"] is None else ("yes" if r["match"] else "NO")] for r in data["recon"]], 9)
    f = data["fact"]
    table(["Fact figure", "Value"],
          [["analytics.fact_order_items rows", f.get("fact_order_items", "n/a")],
           ["analytics.fact_payments rows", f.get("fact_payments", "n/a")],
           ["valid staged line items with an order", f.get("valid_items", "n/a")],
           ["invalid staged line items (excluded)", f.get("invalid_items", "n/a")]], 9)
    doc.add_heading("6. Pipeline run history (last 5 runs)", 1)
    if data["runs"]:
        table(["Run", "Started", "Finished", "Status", "Error"], data["runs"], 8)
    else:
        doc.add_paragraph("(pipeline.run_log not available)")
    doc.add_heading("7. dbt results", 1)
    d = data["dbt"]
    if d:
        table(["Kind", "pass", "warn", "fail / error", "skipped"],
              [[k, d[k].get("pass", 0) + d[k].get("success", 0), d[k].get("warn", 0),
                d[k].get("fail", 0) + d[k].get("error", 0), d[k].get("skipped", 0)] for k in ("models", "tests")], 9)
    else:
        doc.add_paragraph("(no run_results.json found: run dbt run and dbt test, then generate again)")
    doc.add_heading("8. Key points", 1)
    for t in takeaways(data):
        doc.add_paragraph(t, style="List Bullet")
    doc.add_heading("9. Limitations", 1)
    for s in ["Dimensions keep only the current value (Type 1); history is not tracked.",
              "Deleted source rows are not detected by incremental loading.",
              "Revenue and payment-success definitions are set in dbt_project/dbt_project.yml and should match the status values in section 4."]:
        doc.add_paragraph(s, style="List Bullet")
    from src.incidents import INCIDENTS, NOTE
    doc.add_heading("10. Operational issues encountered and how they were resolved", 1)
    doc.add_paragraph(NOTE)
    table(["ID", "Time", "Where", "What was seen", "Cause", "How it was fixed", "Lesson"],
          [[i[k] for k in ("id", "when", "where", "symptom", "cause", "fix", "lesson")] for i in INCIDENTS], 7.5)
    if data["errors"]:
        doc.add_heading("Check errors", 1)
        for e in data["errors"]:
            doc.add_paragraph(e, style="List Bullet")
    doc.save(path)
