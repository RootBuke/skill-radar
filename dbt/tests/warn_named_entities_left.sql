{{ config(severity='warn') }}

select slug
from {{ ref('stg_jobs') }}
where description_text ~ '&[a-zA-Z]+;'
