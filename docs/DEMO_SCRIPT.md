# Demo script (5 to 10 minutes)

Practise this out loud twice. Have the terminal, pgAdmin (or psql) and the dbt lineage page open before you start.

| Time | Show | Say (in your own words) |
|---|---|---|
| 0:00 | README architecture diagram | Source (Supabase, read-only) -> Python extract/load -> warehouse staging -> dbt -> star schema -> SQL analysis. |
| 0:45 | `python -m src.main` | Watch the log: chunks, row counts, watermark. |
| 2:00 | `sql/reconcile_counts.sql` A and B | Source and staging counts match. |
| 2:45 | Run the pipeline a second time | Few or zero rows: only changed rows are read; no duplicates (query C). |
| 3:30 | `pipeline.watermarks` and `run_log` | This is how it remembers where it stopped, and the history of runs. |
| 4:15 | Wrong password in `.env`, run again | Retries 3 times, run recorded as failed, nothing corrupted. Then fix and run: it recovers. |
| 5:30 | `dbt run` then `dbt test` | Staging cleans, marts build the star schema, tests prove integrity. |
| 6:45 | Lineage graph | Sources -> staging -> dimensions and facts. |
| 7:30 | One analysis query + interpretation | Business meaning, not just numbers. |
| 8:30 | Data Quality Report | The three most important problems and how each was handled. |
| 9:15 | What I would improve | Type 2 history, scheduling, alerting. |
