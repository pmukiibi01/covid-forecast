-- Staging model for case reports
with source_data as (
    select * from surveillance.case_reports
),

renamed as (
    select
        id,
        case_id,
        district,
        subcounty,
        parish,
        village,
        age_group,
        gender,
        case_status,
        test_type,
        test_result,
        symptom_onset_date,
        test_date,
        report_date,
        outcome,
        outcome_date,
        st_x(location) as longitude,
        st_y(location) as latitude,
        created_at,
        updated_at
    from source_data
),

final as (
    select
        *,
        case 
            when age_group = '0-4' then 1
            when age_group = '5-14' then 2
            when age_group = '15-24' then 3
            when age_group = '25-34' then 4
            when age_group = '35-44' then 5
            when age_group = '45-54' then 6
            when age_group = '55-64' then 7
            when age_group = '65+' then 8
            else 0
        end as age_group_numeric,
        
        case 
            when test_result = 'positive' then 1
            when test_result = 'negative' then 0
            else null
        end as is_positive,
        
        case 
            when outcome = 'recovered' then 1
            when outcome = 'death' then 0
            else null
        end as is_recovered,
        
        case 
            when outcome = 'death' then 1
            else 0
        end as is_death,
        
        extract(dow from report_date) as day_of_week,
        extract(month from report_date) as month,
        extract(year from report_date) as year,
        extract(quarter from report_date) as quarter
        
    from renamed
)

select * from final