-- District-level summary mart
with daily_cases as (
    select * from {{ ref('daily_cases_summary') }}
),

facility_capacity as (
    select * from {{ ref('stg_facility_capacity') }}
),

district_totals as (
    select
        district,
        sum(total_cases) as total_cases_all_time,
        sum(positive_cases) as total_positive_cases,
        sum(deaths) as total_deaths,
        sum(recovered) as total_recovered,
        sum(active_cases) as current_active_cases,
        
        -- Latest 7-day averages
        avg(positive_cases_7day_avg) as avg_positive_cases_7day,
        avg(total_cases_7day_avg) as avg_total_cases_7day,
        
        -- Latest metrics
        max(report_date) as latest_report_date,
        max(positivity_rate) as max_positivity_rate,
        max(case_fatality_rate) as max_case_fatality_rate,
        max(recovery_rate) as max_recovery_rate
        
    from daily_cases
    group by district
),

facility_summary as (
    select
        district,
        count(distinct facility_id) as total_facilities,
        sum(total_beds) as total_beds,
        sum(occupied_beds) as total_occupied_beds,
        sum(icu_beds) as total_icu_beds,
        sum(icu_occupied) as total_icu_occupied,
        sum(oxygen_plants) as total_oxygen_plants,
        sum(oxygen_capacity) as total_oxygen_capacity,
        sum(pulse_oximeters) as total_pulse_oximeters,
        sum(staff_count) as total_staff,
        
        -- Capacity metrics
        avg(bed_occupancy_rate) as avg_bed_occupancy_rate,
        avg(icu_occupancy_rate) as avg_icu_occupancy_rate,
        max(is_high_occupancy) as has_high_occupancy_facilities,
        max(is_icu_critical) as has_critical_icu_facilities
        
    from facility_capacity
    group by district
),

final as (
    select
        dt.*,
        fs.total_facilities,
        fs.total_beds,
        fs.total_occupied_beds,
        fs.total_icu_beds,
        fs.total_icu_occupied,
        fs.total_oxygen_plants,
        fs.total_oxygen_capacity,
        fs.total_pulse_oximeters,
        fs.total_staff,
        fs.avg_bed_occupancy_rate,
        fs.avg_icu_occupancy_rate,
        fs.has_high_occupancy_facilities,
        fs.has_critical_icu_facilities,
        
        -- Calculated metrics
        case 
            when fs.total_beds > 0 then (fs.total_occupied_beds::float / fs.total_beds::float) * 100
            else null
        end as overall_bed_occupancy_rate,
        
        case 
            when fs.total_icu_beds > 0 then (fs.total_icu_occupied::float / fs.total_icu_beds::float) * 100
            else null
        end as overall_icu_occupancy_rate,
        
        (fs.total_beds - fs.total_occupied_beds) as available_beds,
        (fs.total_icu_beds - fs.total_icu_occupied) as available_icu_beds
        
    from district_totals dt
    left join facility_summary fs on dt.district = fs.district
)

select * from final