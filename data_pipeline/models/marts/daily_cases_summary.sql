-- Daily cases summary mart
with case_reports as (
    select * from {{ ref('stg_case_reports') }}
),

daily_cases as (
    select
        report_date,
        district,
        count(*) as total_cases,
        sum(is_positive) as positive_cases,
        sum(is_death) as deaths,
        sum(is_recovered) as recovered,
        count(*) - sum(coalesce(is_recovered, 0)) - sum(coalesce(is_death, 0)) as active_cases,
        
        -- Demographics
        sum(case when gender = 'male' then 1 else 0 end) as male_cases,
        sum(case when gender = 'female' then 1 else 0 end) as female_cases,
        
        -- Age groups
        sum(case when age_group = '0-4' then 1 else 0 end) as age_0_4,
        sum(case when age_group = '5-14' then 1 else 0 end) as age_5_14,
        sum(case when age_group = '15-24' then 1 else 0 end) as age_15_24,
        sum(case when age_group = '25-34' then 1 else 0 end) as age_25_34,
        sum(case when age_group = '35-44' then 1 else 0 end) as age_35_44,
        sum(case when age_group = '45-54' then 1 else 0 end) as age_45_54,
        sum(case when age_group = '55-64' then 1 else 0 end) as age_55_64,
        sum(case when age_group = '65+' then 1 else 0 end) as age_65_plus,
        
        -- Test types
        sum(case when test_type = 'PCR' then 1 else 0 end) as pcr_tests,
        sum(case when test_type = 'RDT' then 1 else 0 end) as rdt_tests,
        
        -- Outcomes
        sum(case when outcome = 'recovered' then 1 else 0 end) as recovered_cases,
        sum(case when outcome = 'death' then 1 else 0 end) as death_cases,
        sum(case when outcome is null then 1 else 0 end) as pending_outcome
        
    from case_reports
    group by report_date, district
),

final as (
    select
        *,
        case 
            when total_cases > 0 then (positive_cases::float / total_cases::float) * 100
            else 0
        end as positivity_rate,
        
        case 
            when positive_cases > 0 then (deaths::float / positive_cases::float) * 100
            else 0
        end as case_fatality_rate,
        
        case 
            when positive_cases > 0 then (recovered::float / positive_cases::float) * 100
            else 0
        end as recovery_rate,
        
        -- Rolling averages
        avg(positive_cases) over (
            partition by district 
            order by report_date 
            rows between 6 preceding and current row
        ) as positive_cases_7day_avg,
        
        avg(total_cases) over (
            partition by district 
            order by report_date 
            rows between 6 preceding and current row
        ) as total_cases_7day_avg
        
    from daily_cases
)

select * from final