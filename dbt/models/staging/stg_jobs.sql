with source as (

    select * from {{ source('raw', 'arbeitnow_jobs') }}

),

parsed as (

    select
        slug,
        payload ->> 'title'                                 as title,
        payload ->> 'company_name'                          as company_name,
        nullif(btrim(payload ->> 'location'), '')           as location,
        coalesce((payload ->> 'remote')::boolean, false)    as is_remote,
        payload ->> 'url'                                   as url,
        to_timestamp((payload ->> 'created_at')::bigint)    as posted_at,
        array(select jsonb_array_elements_text(coalesce(payload -> 'tags', '[]'::jsonb)))
                                                            as tags,
        array(select jsonb_array_elements_text(coalesce(payload -> 'job_types', '[]'::jsonb)))
                                                            as job_types,
        {{ html_to_text("payload ->> 'description'") }}     as description_text,
        first_seen_at,
        last_seen_at
    from source

),

flagged as (

    select
        *,
        concat_ws(' ', title, array_to_string(tags, ' '))
            ~* '{{ var("tech_role_regex") }}'               as is_tech_role,
        case
            when concat_ws(' ', title, array_to_string(job_types, ' '))
                ~* '{{ var("student_role_regex") }}' then 'student'
            when concat_ws(' ', title, array_to_string(job_types, ' '))
                ~* '{{ var("junior_role_regex") }}' then 'junior'
            else 'other'
        end                                                 as level_rule
    from parsed

)

select * from flagged
