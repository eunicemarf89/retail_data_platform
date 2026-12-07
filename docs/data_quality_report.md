# Data Quality Report

**Project:** Online Retail Data Platform | **Group:** 158 (Cohort 1) | **Generated from live queries on:** 2026-12-07 11:39

## Authors

- **Eunice Maafia Marfo**: Group 158 leader; built the project with Claude, and ran and tested it
- **Michael Kpikpitse**: Group 31 leader; collaborated so that one GitHub link is submitted; reviewed the work and ran it

## Contribution and AI-use statement

The other registered members of Group 158 did not contribute to this project. The project was built by Eunice Maafia Marfo, who used Claude (an AI assistant) for drafting, explanations and debugging, as permitted by the Incubator Hub announcement of 30 November 2026. She ran the pipeline, dbt and the tests, and she can explain every part of the work. Michael Kpikpitse, leader of Group 31, who could not work on the project on his own computer, collaborated with her so that one GitHub link is submitted; he reviewed the work and ran it.

## 1. Scope and method

- Source: Supabase PostgreSQL, schema `shop`, 7 tables, read-only user.
- Method: every figure below was produced by running the SQL in `src/dq_checks.py` against the source (`python scripts/generate_dq_report.py`). Staging, fact and dbt figures come from the warehouse and from dbt's `run_results.json`.
- Percentages are the count divided by the rows of the table concerned.

## 2. Dataset overview

| Table | Rows | First updated_at | Last updated_at |
|---|---|---|---|
| categories | 8 | 2025-10-19 04:14:12 | 2025-10-19 04:14:12 |
| customers | 310 | 2025-04-05 10:00:00 | 2026-11-23 10:00:00 |
| addresses | 465 | 2025-04-05 10:00:00 | 2026-11-23 10:00:00 |
| products | 48 | 2025-10-19 04:22:21 | 2025-10-19 04:22:21 |
| orders | 1500 | 2026-01-28 08:02:32 | 2026-11-23 04:26:23 |
| order_items | 3651 | 2026-01-28 08:02:32 | 2026-12-13 04:26:23 |
| payments | 1583 | 2026-01-28 08:03:32 | 2026-11-23 04:27:23 |

## 3. Findings

| ID | Table.column | Check | Result | Count | % | Why it matters | How it was handled |
|---|---|---|---|---|---|---|---|
| C01 | customers.email | Missing email | Found | 15 | 4.84% | Cannot contact the customer or de-duplicate by email. | Row kept; email stays NULL. (stg_customers) |
| C02 | customers.email | Email with capital letters or spaces | Found | 18 | 5.81% | The same address typed two ways will not match. | Lower-cased and trimmed. (stg_customers) |
| C03 | customers.email | Email that does not look like an email | None found | 0 | 0.00% | Invalid contact data. | Set to NULL in staging (pattern check). (stg_customers) |
| C04 | customers.email | Customers sharing an email (duplicates) | Found | 20 | 6.45% | One person may exist twice, which inflates customer counts. | Flagged with is_duplicate_email; not deleted. (stg_customers, dim_customer) |
| C05 | customers.first_name / last_name | Names with stray spaces or blank | None found | 0 | 0.00% | Inconsistent names break matching and reports. | Trimmed and capitalised; blanks become NULL. (stg_customers) |
| C06 | customers.signup_date | Missing signup date | None found | 0 | 0.00% | Customer age and cohort analysis impossible. | Kept as NULL. (stg_customers) |
| C07 | customers.(no orders) | Customers who never ordered | Info | 1 | 0.32% | Registered but inactive customers. | Kept in dim_customer. (dim_customer) |
| C08 | customers.(no address) | Customers with no address | None found | 0 | 0.00% | Region cannot be assigned. | Region shown as Unmapped. (dim_customer) |
| A01 | addresses.state | Extra spellings of the same state | None found | 0 | - | 'lagos' and 'Lagos ' count as different states. | Trimmed and capitalised. (stg_addresses) |
| A02 | addresses.country | Extra spellings of the same country | None found | 0 | - | Country totals split across spellings. | Trimmed and capitalised. (stg_addresses) |
| A03 | addresses.city | Extra spellings of the same city | None found | 0 | - | City totals split across spellings. | Trimmed and capitalised. (stg_addresses) |
| A04 | addresses.state / city | Address with missing or blank state or city | None found | 0 | 0.00% | Region mapping fails. | Blank becomes NULL; region Unmapped. (stg_addresses, dim_customer) |
| A05 | addresses.customer_id | Address pointing at a customer that does not exist | None found | 0 | 0.00% | Orphan rows cannot be joined. | Ignored by the dimension (left join from customers). (dim_customer) |
| P01 | products.sku | Products sharing a SKU | None found | 0 | 0.00% | A SKU should identify one product. | SKU upper-cased and trimmed; duplicates reported. (stg_products) |
| P02 | products.unit_price | Negative product price | None found | 0 | 0.00% | Impossible value. | Set to NULL. (stg_products) |
| P03 | products.cost_price | Cost price higher than selling price | None found | 0 | 0.00% | Negative margin; may be a data entry error. | Reported only. (n/a) |
| P04 | products.category_id | Product without a valid category | None found | 0 | 0.00% | Category reports miss the product. | Shown as Uncategorised. (dim_product) |
| O01 | orders.status | Extra spellings of an order status | Found | 1 | - | One status counted as several (for example Completed / completed). | Lower-cased, trimmed; canceled becomes cancelled. (stg_orders) |
| O02 | orders.status | Missing order status | None found | 0 | 0.00% | Cannot tell whether revenue counts. | Test warns (not_null). (stg_orders schema test) |
| O03 | orders.total_amount | Missing or negative order total | Found | 1 | 0.07% | Header total unusable. | Revenue is computed from line items instead. (fact_order_items) |
| O04 | orders.customer_id | Order pointing at a customer that does not exist | None found | 0 | 0.00% | Orphan orders cannot be attributed. | relationships test; customer_sk left NULL. (schema tests, fact_order_items) |
| O05 | orders.shipping_address_id | Order with no shipping address | None found | 0 | 0.00% | Delivery analysis incomplete. | Reported only. (n/a) |
| O06 | orders.shipping_address_id | Shipping address that does not exist | None found | 0 | 0.00% | Broken reference. | Reported only. (n/a) |
| O07 | orders.(no items) | Order with no line items | Found | 15 | 1.00% | An order without items has no revenue lines. | Not in the fact table. (fact_order_items) |
| O08 | orders.(no payment) | Order with no payment record | Info | 16 | 1.07% | Unpaid, cancelled or missing payment data. | Reported only. (n/a) |
| O09 | orders.updated_at | Orders changed after they were created | Info | 0 | 0.00% | Proves the source is updated, so incremental loading is necessary. | Incremental load on updated_at. (src/load.py) |
| I01 | order_items.quantity | Quantity zero or negative | Found | 5 | 0.14% | Zero or negative revenue lines. | Line flagged is_valid_line = false and excluded from the fact. (stg_order_items) |
| I02 | order_items.unit_price | Negative unit price | None found | 0 | 0.00% | Impossible value. | Line excluded from the fact. (stg_order_items) |
| I03 | order_items.discount_pct | Discount below 0 or above 100 | None found | 0 | 0.00% | Impossible discount. | Line excluded; range test enforces 0 to 1. (stg_order_items, test) |
| I04 | order_items.discount_pct | Discounts stored as a percent (value above 1) | Info | 1540 | 42.18% | Fraction (0.10) versus percent (10) changes every amount. | Divided by 100 so discount_rate is always 0 to 1. (stg_order_items) |
| I05 | order_items.order_id | Line item whose order does not exist | None found | 0 | 0.00% | Orphan lines cannot be dated or attributed. | Dropped by the inner join to orders. (fact_order_items) |
| I06 | order_items.product_id | Line item whose product does not exist | None found | 0 | 0.00% | Product reports miss the line. | product_sk left NULL; relationships test. (schema tests) |
| I07 | orders.total_amount | Order total differs from the sum of its lines by more than 1 | Found | 7 | 0.47% | Header and lines disagree; one of them is wrong. | Revenue is calculated from line items (line_amount). (fact_order_items) |
| Y01 | payments.order_id | Payment whose order does not exist | None found | 0 | 0.00% | Orphan payments. | Dropped by the inner join to orders. (fact_payments) |
| Y02 | payments.payment_method | Extra spellings of a payment method | None found | 0 | - | Success rate would be split across labels. | Lower-cased, trimmed, spaces become underscores. (stg_payments) |
| Y03 | payments.payment_status | Extra spellings of a payment status | None found | 0 | - | Success counted wrongly. | Lower-cased and trimmed. (stg_payments) |
| Y04 | payments.amount | Missing or negative payment amount | None found | 0 | 0.00% | Unusable amount. | Reported only. (n/a) |
| Y05 | payments.paid_at | Payment dated before its order | Found | 9 | 0.57% | Impossible sequence of events. | Reported only. (n/a) |

Counts for checks measured in *values* (spellings) show how many extra spellings exist, not rows.

## 4. Value distributions

**Order status values**

| status | orders |
|---|---|
| completed | 822 |
| shipped | 153 |
| processing | 126 |
| cancelled | 118 |
| pending | 85 |
| Completed | 69 |
| COMPLETE | 68 |
| refunded | 59 |

**Payment method values**

| payment_method | payments |
|---|---|
| bank_transfer | 349 |
| ussd | 327 |
| pay_on_delivery | 313 |
| wallet | 307 |
| card | 287 |

**Payment status values**

| payment_status | payments |
|---|---|
| successful | 1222 |
| failed | 217 |
| pending | 85 |
| refunded | 59 |

**Address countries (top 15)**

| country | addresses |
|---|---|
| Nigeria | 465 |

**Discount range in order_items**

| min discount_pct | max discount_pct |
|---|---|
| 0.00 | 15.00 |

## 5. Reconciliation: source, staging and fact

| Table | Source rows | Staging rows | Match |
|---|---|---|---|
| categories | 8 | 8 | yes |
| customers | 310 | 310 | yes |
| addresses | 465 | 465 | yes |
| products | 48 | 48 | yes |
| orders | 1500 | 1500 | yes |
| order_items | 3651 | 3651 | yes |
| payments | 1583 | 1583 | yes |

| Fact figure | Value |
|---|---|
| analytics.fact_order_items rows | 3646 |
| analytics.fact_payments rows | 1583 |
| valid staged line items with an order | 3646 |
| invalid staged line items (excluded) | 5 |

## 6. Pipeline run history (last 5 runs)

| Run | Started | Finished | Status | Error |
|---|---|---|---|---|
| 857ac623 | 2026-12-07 11:33:06 | 2026-12-07 11:33:16 | success |  |
| b65e4132 | 2026-12-07 11:31:13 | 2026-12-07 11:31:19 | success |  |
| 730f1b4f | 2026-12-07 11:31:05 | 2026-12-07 11:31:11 | success |  |
| bb858f21 | 2026-12-07 11:30:56 | 2026-12-07 11:31:01 | success |  |
| 3900d727 | 2026-12-07 11:30:45 | 2026-12-07 11:30:53 | success |  |

## 7. dbt results

Read from `dbt_project/target/run_results.json` (generated 2026-12-07T11:39:21).

| Kind | pass | warn | fail / error | skipped |
|---|---|---|---|---|
| models | 0 | 0 | 0 | 0 |
| tests | 53 | 0 | 0 | 0 |

## 8. Key points

- 34 defect checks were run: 9 found something, 25 found nothing.
- Customers sharing an email (duplicates) (customers.email): 20 (6.45%). Flagged with is_duplicate_email; not deleted.
- Email with capital letters or spaces (customers.email): 18 (5.81%). Lower-cased and trimmed.
- Missing email (customers.email): 15 (4.84%). Row kept; email stays NULL.
- Order with no line items (orders.(no items)): 15 (1.00%). Not in the fact table.
- Payment dated before its order (payments.paid_at): 9 (0.57%). Reported only.
- The fact table holds 3646 rows against 3646 valid staged line items (difference 0).

## 9. Limitations

- Dimensions keep only the current value (Type 1); history is not tracked.
- Deleted source rows are not detected by incremental loading.
- Revenue and payment-success definitions are set in `dbt_project/dbt_project.yml` and should match the status values listed in section 4.

## 10. Operational issues encountered and how they were resolved

The work was done over a poor internet connection. That is the most likely cause of the download time-outs and of the dropped database connection below, and it is why the pipeline now reads in short, retried pages. Times are from the screenshots (5 December 2026).

| ID | Time | Where | What was seen | Cause | How it was fixed | Lesson |
|---|---|---|---|---|---|---|
| E1 | 08:29 | Terminal (PostgreSQL) | `psql postgres "CREATE DATABASE retail_dw;"` did not create the database | The SQL text was passed to psql as if it were a database name; psql needs the -c option. | Created retail_dw in pgAdmin (right-click Databases, Create), or: psql -U postgres -c "CREATE DATABASE retail_dw;". | Run SQL in pgAdmin, or use psql -c. |
| E2 | 09:39, 09:44 | pip install -r requirements.txt | ReadTimeoutError: HTTPSConnectionPool(host='files.pythonhosted.org'): Read timed out | Slow, unstable internet while downloading packages. | pip install --default-timeout=300 -r requirements.txt, repeated until it finished (09:53). | Use a longer timeout on a poor connection; already-downloaded files are reused. |
| E3 | 10:00 | VS Code (Run button) | ConnectionRefusedError: [WinError 10061] ... debugpy launcher | The file was started with VS Code's debugger, which could not attach. Not a project error. | Run from the terminal: python -m src.main (do not use the Run/Debug button). | Always run the pipeline from the terminal, in the project root. |
| E4 | 10:16 to 10:27 | git push | fatal: repository "https://github.com/" not found; Could not resolve host: github.comeunicemarf89 | The remote address was typed incompletely (the user/repository part and the slash were missing). | git remote set-url origin https://github.com/eunicemarf89/retail_data_platform.git, then git push -u origin main (the push succeeded at 10:27 after browser sign-in). | Check the address with git remote -v. Avoid --force once other people push to the repository. |
| E5 | 10:16 onward | git add / commit | warning: LF will be replaced by CRLF the next time Git touches it | Windows line-ending notice. | Harmless; optional: git config core.autocrlf true. | A warning, not an error. |
| E6 | 11:44 | python -m src.main (loading orders) | psycopg2.OperationalError: server closed the connection unexpectedly (after 1,500 orders rows) | The remote source connection was dropped during one long read; the unstable internet made this likely. | The orders transaction was rolled back, so nothing partial was kept. The extractor now reads short pages, retries a failed page with a fresh connection, and the default page size is 1,000. | On a poor connection raise MAX_RETRIES and RETRY_WAIT_SECONDS, lower EXTRACT_CHUNK_SIZE, and simply run again. |
| E7 | 12:18, 15:30 | python -m src.main | ModuleNotFoundError: No module named 'src' | The command was run from the dbt_project folder, then from the folder above the project, not from the project root. | cd to the folder that contains src, sql and README.md, then run it again. | Run all python commands from the project root. |
| E8 | 15:39 | dbt | MissingArgumentsPropertyInGenericTestDeprecation warning (relationships tests); dbt version 1.13.0-b1 | A pre-release dbt version prefers test settings under an 'arguments' property. | Warning only: all models and tests still ran. Optionally move to a stable dbt release. | Read warnings, but they are not failures. |
| E9 | 15:39 to 15:41 | dbt run / dbt test | fact_order_items built with SELECT 0 (zero rows) while all 52 tests passed | Orders and order_items had not been loaded (E6), so there was nothing to put in the fact; tests on empty tables pass vacuously. Also, an incremental model whose table already exists but is empty could never fill. | Reload all tables, then dbt run. The model now treats an empty table as 'load everything', and the new test assert_fact_not_empty fails when a fact table is empty. | Always check row counts, not only test colours. |
| E10 | 15:53 | VS Code (warehouse_ddl.sql) | Red errors such as 'Incorrect syntax near staging. Expecting (' in the SQL file | The SQL Server (MSSQL) extension was checking a PostgreSQL file as if it were T-SQL: a false alarm. | Ignore them, or set the file's language mode to PostgreSQL. The SQL ran correctly in pgAdmin. | Run PostgreSQL scripts in pgAdmin or psql. |
| E11 | 16:28, 17:42 | Browser (dbt docs) | localhost:8080 failed to load (ERR_TIMED_OUT) when the address was sent to a web search | The address was typed into a search box, and the docs server must be running first. | dbt docs generate, then dbt docs serve, and open http://localhost:8080 in the address bar (it worked at 17:42). | Start the docs server first; type the address in the address bar. |
