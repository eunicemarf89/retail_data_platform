-- explore_source.sql: run these in the SOURCE database (read-only) BEFORE building anything.
-- Your Data Quality Report is built from what THESE queries show. Record every number.

-- E0. Do the real column types match staging DDL? (compare with sql/warehouse_ddl.sql)
SELECT table_name, ordinal_position, column_name, data_type
FROM information_schema.columns WHERE table_schema = 'shop'
ORDER BY table_name, ordinal_position;

-- E1. Row counts and update range per table
SELECT 'categories' t, count(*) n, min(updated_at) first_upd, max(updated_at) last_upd FROM shop.categories
UNION ALL SELECT 'customers',   count(*), min(updated_at), max(updated_at) FROM shop.customers
UNION ALL SELECT 'addresses',   count(*), min(updated_at), max(updated_at) FROM shop.addresses
UNION ALL SELECT 'products',    count(*), min(updated_at), max(updated_at) FROM shop.products
UNION ALL SELECT 'orders',      count(*), min(updated_at), max(updated_at) FROM shop.orders
UNION ALL SELECT 'order_items', count(*), min(updated_at), max(updated_at) FROM shop.order_items
UNION ALL SELECT 'payments',    count(*), min(updated_at), max(updated_at) FROM shop.payments;

-- E2. NULLs in important columns
SELECT count(*) FILTER (WHERE email IS NULL)      AS null_email,
       count(*) FILTER (WHERE phone IS NULL)      AS null_phone,
       count(*) FILTER (WHERE signup_date IS NULL) AS null_signup,
       count(*) FILTER (WHERE first_name IS NULL OR trim(first_name) = '') AS blank_first_name
FROM shop.customers;
SELECT count(*) FILTER (WHERE shipping_address_id IS NULL) AS null_ship_addr,
       count(*) FILTER (WHERE total_amount IS NULL)        AS null_total,
       count(*) FILTER (WHERE order_date IS NULL)          AS null_order_date
FROM shop.orders;

-- E3. Duplicates by business meaning (not just primary key)
SELECT lower(trim(email)) AS email, count(*) FROM shop.customers
WHERE email IS NOT NULL GROUP BY 1 HAVING count(*) > 1 ORDER BY 2 DESC LIMIT 20;
SELECT sku, count(*) FROM shop.products GROUP BY sku HAVING count(*) > 1;

-- E4. Inconsistent text values: look for the same thing spelled several ways
SELECT status, count(*) FROM shop.orders GROUP BY status ORDER BY 2 DESC;
SELECT payment_method, count(*) FROM shop.payments GROUP BY payment_method ORDER BY 2 DESC;
SELECT payment_status, count(*) FROM shop.payments GROUP BY payment_status ORDER BY 2 DESC;
SELECT country, state, city, count(*) FROM shop.addresses GROUP BY 1,2,3 ORDER BY 4 DESC LIMIT 40;
SELECT count(*) FILTER (WHERE email <> lower(trim(email))) AS email_needs_cleaning,
       count(*) FILTER (WHERE first_name <> trim(first_name)) AS name_has_spaces
FROM shop.customers;

-- E5. Impossible values
SELECT count(*) FILTER (WHERE quantity <= 0)                AS bad_quantity,
       count(*) FILTER (WHERE unit_price < 0)               AS negative_price,
       count(*) FILTER (WHERE discount_pct < 0 OR discount_pct > 100) AS discount_out_of_range,
       min(discount_pct) AS min_discount, max(discount_pct) AS max_discount
FROM shop.order_items;
SELECT count(*) FILTER (WHERE unit_price < 0) AS neg_price, count(*) FILTER (WHERE cost_price > unit_price) AS cost_over_price
FROM shop.products;

-- E6. Orphans: child rows pointing at parents that do not exist
SELECT count(*) AS orders_no_customer FROM shop.orders o
LEFT JOIN shop.customers c USING (customer_id) WHERE c.customer_id IS NULL;
SELECT count(*) AS items_no_order FROM shop.order_items i
LEFT JOIN shop.orders o USING (order_id) WHERE o.order_id IS NULL;
SELECT count(*) AS items_no_product FROM shop.order_items i
LEFT JOIN shop.products p USING (product_id) WHERE p.product_id IS NULL;
SELECT count(*) AS payments_no_order FROM shop.payments p
LEFT JOIN shop.orders o USING (order_id) WHERE o.order_id IS NULL;

-- E7. Business-rule checks
-- Orders whose header total differs from the sum of their line items:
SELECT count(*) AS total_mismatch FROM (
  SELECT o.order_id FROM shop.orders o JOIN shop.order_items i USING (order_id)
  GROUP BY o.order_id, o.total_amount
  HAVING abs(o.total_amount - sum(i.quantity * i.unit_price * (1 - i.discount_pct))) > 1) x;
-- (If this is large, try discount_pct/100 in the formula: you are testing fraction vs percent.)
SELECT count(*) AS orders_without_items FROM shop.orders o
WHERE NOT EXISTS (SELECT 1 FROM shop.order_items i WHERE i.order_id = o.order_id);
SELECT count(*) AS paid_before_ordered FROM shop.payments p
JOIN shop.orders o USING (order_id) WHERE p.paid_at < o.order_date;
SELECT count(*) AS customers_without_orders FROM shop.customers c
WHERE NOT EXISTS (SELECT 1 FROM shop.orders o WHERE o.customer_id = c.customer_id);

-- E8. Do updates really happen? (needed to justify incremental loading)
SELECT count(*) FILTER (WHERE updated_at > created_at) AS changed_after_creation, count(*) AS total
FROM shop.orders;
