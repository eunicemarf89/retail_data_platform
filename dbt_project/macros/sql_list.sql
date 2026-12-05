{#- Turn a YAML list into a SQL list: ['a','b'] -> 'a','b' -#}
{% macro sql_list(values) -%}
    {{ "'" ~ (values | join("','")) ~ "'" }}
{%- endmacro %}
