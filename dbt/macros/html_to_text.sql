{% macro html_to_text(column) -%}
    btrim(
        regexp_replace(
            replace(replace(replace(replace(replace(replace(
                regexp_replace({{ column }}, '<[^>]+>', ' ', 'g'),
                '&nbsp;', ' '),
                '&amp;', '&'),
                '&lt;', '<'),
                '&gt;', '>'),
                '&quot;', '"'),
                '&#39;', ''''),
            '\s+', ' ', 'g'
        )
    )
{%- endmacro %}
