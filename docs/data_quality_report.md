# Data Quality Report

**Project:** Online Retail Data Platform | **Group:** 158 | **Prepared by:** [your name] | **Date run:** [date]

> **Rule for this report:** write down only what YOUR queries found. A line that says "checked, none found" is good evidence. Do not describe a problem you did not observe. Every number must come from `sql/explore_source.sql` (or `dbt test`) run by you, and you must be able to re-run it in the demo.

## 1. Scope and method
- Source: Supabase PostgreSQL, schema `shop`, 7 tables, read-only user.
- Method: profiling queries E0 to E8 in `sql/explore_source.sql`, then `dbt test`.
- Run on: [date and time]. Row counts below are from that run (they can change if the source is updated).

## 2. Dataset overview (fill from E1)
| Table | Rows | First updated_at | Last updated_at |
|---|---|---|---|
| categories | [ ] | [ ] | [ ] |
| customers | [ ] | [ ] | [ ] |
| addresses | [ ] | [ ] | [ ] |
| products | [ ] | [ ] | [ ] |
| orders | [ ] | [ ] | [ ] |
| order_items | [ ] | [ ] | [ ] |
| payments | [ ] | [ ] | [ ] |

## 3. Findings (one row per check; fill every column)
Replace each `[ ]`. If nothing was found, write 0 and "none found".

| # | Check (query) | Table.column | Found | Count | % of rows | Why it matters | Treatment | Where handled |
|---|---|---|---|---|---|---|---|---|
| 1 | NULL emails (E2) | customers.email | [ ] | [ ] | [ ] | cannot contact or de-duplicate | keep row, email stays NULL | stg_customers |
| 2 | Emails needing cleaning (E4) | customers.email | [ ] | [ ] | [ ] | case/space differences break matching | lower + trim; invalid format set NULL | stg_customers |
| 3 | Duplicate emails (E3) | customers.email | [ ] | [ ] | [ ] | same person may exist twice | flag `is_duplicate_email`, do not delete | stg_customers, dim_customer |
| 4 | Name spacing / casing (E4) | customers.first_name | [ ] | [ ] | [ ] | inconsistent reporting | trim + initcap | stg_customers |
| 5 | Order status spellings (E4) | orders.status | [ ] | [ ] | [ ] | one status counted as several | lower + trim; canceled to cancelled | stg_orders |
| 6 | Payment method / status spellings (E4) | payments.* | [ ] | [ ] | [ ] | success rate split across labels | lower + trim | stg_payments |
| 7 | City/state/country variants (E4) | addresses.* | [ ] | [ ] | [ ] | region mapping fails | initcap + trim; extend seed | stg_addresses, seed |
| 8 | Quantity <= 0 (E5) | order_items.quantity | [ ] | [ ] | [ ] | negative or zero revenue | excluded from fact (is_valid_line) | stg_order_items |
| 9 | Negative prices (E5) | order_items / products.unit_price | [ ] | [ ] | [ ] | impossible | price set NULL / line excluded | stg_products, stg_order_items |
| 10 | Discount out of range / scale (E5) | order_items.discount_pct | [ ] | [ ] | [ ] | percent vs fraction changes every amount | normalised to a 0..1 rate; test enforces range | stg_order_items, test |
| 11 | Orphans (E6) | orders/order_items/payments FKs | [ ] | [ ] | [ ] | rows cannot join to a parent | fact uses inner join to orders; relationships tests | fact models, tests |
| 12 | Order total vs sum of items (E7) | orders.total_amount | [ ] | [ ] | [ ] | header and lines disagree | revenue is computed from line items | fact_order_items |
| 13 | Orders without items (E7) | orders | [ ] | [ ] | [ ] | no revenue lines | not in fact | n/a |
| 14 | Payments before order date (E7) | payments.paid_at | [ ] | [ ] | [ ] | time travel | reported only | n/a |
| 15 | Customers without orders (E7) | customers | [ ] | [ ] | [ ] | inactive or new | kept in dimension | dim_customer |
| 16 | Rows changed after creation (E8) | orders.updated_at | [ ] | [ ] | [ ] | proves updates happen, so incremental load is needed | incremental load on updated_at | load.py |

## 4. Reconciliation (fill from `sql/reconcile_counts.sql`)
| Table | Source rows | Staging rows | Match? |
|---|---|---|---|
| [fill all 7] | [ ] | [ ] | [ ] |

Fact rows: [ ]. Valid staged line items with an existing order: [ ]. Difference explained by: [ ].

## 5. Test results (fill from `dbt test`)
Passed: [ ] | Warned: [ ] | Failed: [ ]. For any warn or fail, state the cause and what you did.

## 6. Residual risks and what you would do next
Write 3 to 5 honest sentences: for example assumptions about status values, the seed mapping you built from the real states, issues you reported but did not fix.
