select slug, skill
from {{ ref('fct_job_skills') }}
group by slug, skill
having count(*) > 1
