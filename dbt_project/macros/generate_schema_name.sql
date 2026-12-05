{#- Use the schema we ask for exactly (analytics, dbt_staging), instead of dbt's default
    "<target schema>_<custom schema>" which would create analytics_analytics. -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
