with job_skills as (

    select
        job_skills.slug,
        job_skills.skill,
        jobs.role_family
    from {{ ref('fct_job_skills') }} as job_skills
    inner join {{ ref('fct_jobs') }} as jobs on jobs.slug = job_skills.slug

),

totals as (

    select role_family, count(*) as n_jobs
    from {{ ref('fct_jobs') }}
    group by role_family

    union all

    select 'all', count(*)
    from {{ ref('fct_jobs') }}

),

counts as (

    select role_family, skill, count(*) as n_postings
    from job_skills
    group by role_family, skill

    union all

    select 'all', skill, count(*)
    from job_skills
    group by skill

)

select
    counts.role_family,
    counts.skill,
    counts.n_postings,
    totals.n_jobs,
    round(counts.n_postings::numeric / totals.n_jobs, 4) as share
from counts
inner join totals on totals.role_family = counts.role_family
