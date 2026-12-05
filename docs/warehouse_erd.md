# Warehouse ERD (star schema)

Two facts at two different grains, three dimensions.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : "customer_sk"
    DIM_PRODUCT  ||--o{ FACT_ORDER_ITEMS : "product_sk"
    DIM_DATE     ||--o{ FACT_ORDER_ITEMS : "date_key"
    DIM_CUSTOMER ||--o{ FACT_PAYMENTS    : "customer_sk"
    DIM_DATE     ||--o{ FACT_PAYMENTS    : "date_key"

    DIM_CUSTOMER {
        text customer_sk PK
        bigint customer_id UK
        text full_name
        text email
        date signup_date
        boolean is_active
        boolean is_duplicate_email
        text city
        text state
        text country
        text region
    }
    DIM_PRODUCT {
        text product_sk PK
        bigint product_id UK
        text sku
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
    }
    DIM_DATE {
        int date_key PK
        date date_day
        int year
        int quarter
        int month
        text year_month
        int day_of_week
        boolean is_weekend
    }
    FACT_ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id
        text customer_sk FK
        text product_sk FK
        int date_key FK
        int quantity
        numeric unit_price
        numeric discount_rate
        numeric line_amount
        text order_status
        boolean is_revenue
        timestamptz source_updated_at
    }
    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id
        text customer_sk FK
        int date_key FK
        text payment_method
        text payment_status
        boolean is_successful
        numeric amount
    }
```

**Grain.** `fact_order_items`: one row per valid order line item. `fact_payments`: one row per payment attempt.
**Why two facts?** An order has many items and many payments. Joining them would repeat every payment once per item and inflate totals.
**Surrogate keys.** `customer_sk` and `product_sk` are deterministic hashes of the source ID (dbt_utils), so rebuilding never changes them.
**SCD.** Dimensions are Type 1 (overwritten). Type 2 (history) is a stretch goal and is not implemented.
