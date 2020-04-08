-- Staging model for facility capacity
with source_data as (
    select * from surveillance.facility_capacity
),

renamed as (
    select
        id,
        facility_id,
        facility_name,
        district,
        facility_type,
        total_beds,
        occupied_beds,
        icu_beds,
        icu_occupied,
        oxygen_plants,
        oxygen_capacity,
        pulse_oximeters,
        staff_count,
        report_date,
        st_x(location) as longitude,
        st_y(location) as latitude,
        created_at
    from source_data
),

final as (
    select
        *,
        case 
            when total_beds > 0 then (occupied_beds::float / total_beds::float) * 100
            else null
        end as bed_occupancy_rate,
        
        case 
            when icu_beds > 0 then (icu_occupied::float / icu_beds::float) * 100
            else null
        end as icu_occupancy_rate,
        
        (total_beds - occupied_beds) as available_beds,
        (icu_beds - icu_occupied) as available_icu_beds,
        
        case 
            when total_beds > 0 and (occupied_beds::float / total_beds::float) > 0.8 then 1
            else 0
        end as is_high_occupancy,
        
        case 
            when icu_beds > 0 and (icu_occupied::float / icu_beds::float) > 0.9 then 1
            else 0
        end as is_icu_critical
        
    from renamed
)

select * from final