-- reconcile_counts.sql: prove nothing was lost or invented. Evidence for the demo.

-- A. Run in the SOURCE database:
SELECT 'categories' t, count(*) n FROM shop.categories UNION ALL
SELECT 'customers', count(*) FROM shop.customers UNION ALL
SELECT 'addresses', count(*) FROM shop.addresses UNION ALL
SELECT 'products', count(*) FROM shop.products UNION ALL
SELECT 'orders', count(*) FROM shop.orders UNION ALL
SELECT 'order_items', count(*) FROM shop.order_items UNION ALL
SELECT 'payments', count(*) FROM shop.payments;

-- B. Run in the WAREHOUSE: the staging counts must equal A.
SELECT 'categories' t, count(*) n FROM staging.categories UNION ALL
SELECT 'customers', count(*) FROM staging.customers UNION ALL
SELECT 'addresses', count(*) FROM staging.addresses UNION ALL
SELECT 'products', count(*) FROM staging.products UNION ALL
SELECT 'orders', count(*) FROM staging.orders UNION ALL
SELECT 'order_items', count(*) FROM staging.order_items UNION ALL
SELECT 'payments', count(*) FROM staging.payments;

-- C. Warehouse: idempotency proof. Run the pipeline twice; counts in B must not change.
--    Duplicate check (must return no rows):
SELECT order_id, count(*) FROM staging.orders GROUP BY order_id HAVING count(*) > 1;

-- D. Warehouse: run history and watermarks (screenshot these).
SELECT * FROM pipeline.run_log ORDER BY started_at DESC LIMIT 10;
SELECT * FROM pipeline.run_table_log ORDER BY id DESC LIMIT 20;
SELECT * FROM pipeline.watermarks ORDER BY table_name;

-- E. Warehouse: fact versus valid staged items (the difference is explained by invalid lines / orphans).
SELECT (SELECT count(*) FROM analytics.fact_order_items) AS fact_rows,
       (SELECT count(*) FROM dbt_staging.stg_order_items WHERE is_valid_line) AS valid_staged_items;
