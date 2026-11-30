select slug, posted_at
from {{ ref('stg_jobs') }}
where posted_at > now() + interval '1 day'
