with jobs as (

    select slug from {{ ref('fct_jobs') }}

),

raw_skills as (

    select
        enrichment.slug,
        lower(btrim(skill)) as skill
    from {{ source('enriched', 'job_enrichment') }} as enrichment
    cross join lateral unnest(enrichment.skills) as skill
    inner join jobs on jobs.slug = enrichment.slug

),

aliases as (

    select
        lower(btrim(alias)) as alias,
        lower(btrim(canonical_skill)) as canonical_skill
    from {{ ref('skill_aliases') }}

)

select distinct
    raw_skills.slug,
    coalesce(aliases.canonical_skill, raw_skills.skill) as skill
from raw_skills
left join aliases on aliases.alias = raw_skills.skill
where raw_skills.skill <> ''
