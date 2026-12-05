-- analysis_queries.sql: five business questions on the analytics star schema.
-- Prerequisite: dbt run + dbt test have succeeded. "Revenue" means is_revenue = true
-- (set by the dbt var revenue_order_statuses; confirm it against your status exploration).
-- AFTER each query, write ONE sentence of interpretation in your own words.

-- Q1. Monthly revenue with month-over-month % change (CTE + LAG).
WITH monthly AS (
    SELECT date_trunc('month', d.date_day)::date AS month,
           SUM(f.line_amount)                    AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.date_key
    WHERE f.is_revenue
    GROUP BY 1
)
SELECT month,
       revenue,
       LAG(revenue) OVER (ORDER BY month) AS previous_month,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / NULLIF(LAG(revenue) OVER (ORDER BY month), 0), 2) AS pct_change
FROM monthly
ORDER BY month;
-- Interpretation: ______________________________________________

-- Q2. Top 5 products by revenue inside each category (RANK + PARTITION BY).
WITH product_revenue AS (
    SELECT p.category_name, p.product_name, SUM(f.line_amount) AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_product p ON p.product_sk = f.product_sk
    WHERE f.is_revenue
    GROUP BY p.category_name, p.product_name
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rank_in_category
    FROM product_revenue
)
SELECT category_name, rank_in_category, product_name, revenue
FROM ranked
WHERE rank_in_category <= 5
ORDER BY category_name, rank_in_category;
-- Interpretation: ______________________________________________

-- Q3. Customer lifetime value with Gold / Silver / Bronze tiers (NTILE + CASE).
WITH ltv AS (
    SELECT c.customer_sk, c.full_name, SUM(f.line_amount) AS lifetime_value
    FROM analytics.fact_order_items f
    JOIN analytics.dim_customer c ON c.customer_sk = f.customer_sk
    WHERE f.is_revenue
    GROUP BY c.customer_sk, c.full_name
),
tiered AS (
    SELECT *, NTILE(3) OVER (ORDER BY lifetime_value DESC) AS bucket FROM ltv
)
SELECT full_name, lifetime_value,
       CASE bucket WHEN 1 THEN 'Gold' WHEN 2 THEN 'Silver' ELSE 'Bronze' END AS tier
FROM tiered
ORDER BY lifetime_value DESC;
-- Interpretation: ______________________________________________

-- Q4. Payment success rate by method (grain: one payment attempt, from fact_payments).
SELECT payment_method,
       COUNT(*)                                          AS attempts,
       SUM(CASE WHEN is_successful THEN 1 ELSE 0 END)    AS successful,
       ROUND(100.0 * AVG(CASE WHEN is_successful THEN 1 ELSE 0 END), 2) AS success_rate_pct
FROM analytics.fact_payments
GROUP BY payment_method
ORDER BY success_rate_pct DESC;
-- Interpretation: ______________________________________________

-- Q5. New vs returning customers per month.
WITH customer_months AS (
    SELECT f.customer_sk, date_trunc('month', d.date_day)::date AS month
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.date_key
    WHERE f.is_revenue
    GROUP BY 1, 2
),
first_month AS (
    SELECT customer_sk, MIN(month) AS first_month FROM customer_months GROUP BY customer_sk
)
SELECT cm.month,
       COUNT(*) FILTER (WHERE cm.month = fm.first_month) AS new_customers,
       COUNT(*) FILTER (WHERE cm.month >  fm.first_month) AS returning_customers
FROM customer_months cm
JOIN first_month fm USING (customer_sk)
GROUP BY cm.month
ORDER BY cm.month;
-- Interpretation: ______________________________________________
