select job_skills.slug, job_skills.skill
from {{ ref('fct_job_skills') }} as job_skills
inner join {{ ref('skill_aliases') }} as aliases
    on lower(btrim(aliases.alias)) = job_skills.skill
