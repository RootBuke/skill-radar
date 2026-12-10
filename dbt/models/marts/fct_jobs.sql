with jobs as (

    select * from {{ ref('stg_jobs') }}
    where is_tech_role

),

enrichment as (

    select * from {{ source('enriched', 'job_enrichment') }}

)

select
    jobs.slug,
    jobs.title,
    jobs.company_name,
    jobs.location,
    jobs.is_remote,
    jobs.url,
    jobs.posted_at,
    jobs.first_seen_at,
    enrichment.role_family,
    enrichment.seniority,
    enrichment.german_required,
    enrichment.method,
    enrichment.enriched_at
from jobs
inner join enrichment on enrichment.slug = jobs.slug
where enrichment.role_family is not null
  and enrichment.role_family <> 'other'
