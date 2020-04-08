-- Data quality tests for facility capacity
select *
from {{ ref('stg_facility_capacity') }}
where 
    -- Test for null required fields
    facility_id is null
    or district is null
    or report_date is null
    or created_at is null
    
    -- Test for invalid data
    or (total_beds is not null and total_beds < 0)
    or (occupied_beds is not null and occupied_beds < 0)
    or (occupied_beds > total_beds)
    or (icu_occupied > icu_beds)