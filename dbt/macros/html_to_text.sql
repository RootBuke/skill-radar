{% macro html_to_text(column) -%}
    btrim(
        regexp_replace(
            replace(
                regexp_replace(
                    replace(replace(replace(replace(replace({{ column }},
                        '&lt;', '<'),
                        '&gt;', '>'),
                        '&quot;', '"'),
                        '&#39;', ''''),
                        '&nbsp;', ' '),
                    '<[^>]+>', ' ', 'g'),
                '&amp;', '&'),
            '(\s|&nbsp;)+', ' ', 'g'
        )
    )
{%- endmacro %}
