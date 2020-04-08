-- Data quality tests for case reports
select *
from {{ ref('stg_case_reports') }}
where 
    -- Test for null required fields
    case_id is null
    or district is null
    or report_date is null
    or created_at is null