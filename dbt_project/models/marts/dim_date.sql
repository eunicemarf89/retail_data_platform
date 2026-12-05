-- One row per calendar day, 2020 to 2030 (wide enough for any order date).
with days as (
    select d::date as date_day
    from generate_series('2020-01-01'::date, '2030-12-31'::date, interval '1 day') as d
)
select
    to_char(date_day, 'YYYYMMDD')::int         as date_key,
    date_day,
    extract(year from date_day)::int           as year,
    extract(quarter from date_day)::int        as quarter,
    extract(month from date_day)::int          as month,
    trim(to_char(date_day, 'Month'))           as month_name,
    to_char(date_day, 'YYYY-MM')               as year_month,
    extract(isodow from date_day)::int         as day_of_week,
    trim(to_char(date_day, 'Day'))             as day_name,
    extract(isodow from date_day) in (6, 7)    as is_weekend
from days
