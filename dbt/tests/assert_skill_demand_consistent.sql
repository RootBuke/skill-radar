select role_family, skill, n_postings, n_jobs, share
from {{ ref('mart_skill_demand') }}
where n_postings < 1
   or n_postings > n_jobs
   or share <= 0
   or share > 1
