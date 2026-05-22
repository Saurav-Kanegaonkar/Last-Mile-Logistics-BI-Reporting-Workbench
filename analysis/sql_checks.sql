-- SQL checks for a last-mile logistics BI reporting portfolio.

-- 1. Daily delivery KPI validation by market and mode.
select
  metric_date,
  market,
  delivery_mode,
  sum(total_deliveries) as total_deliveries,
  sum(on_time_deliveries) / nullif(sum(total_deliveries), 0) as on_time_delivery_rate,
  sum(delivery_exceptions) / nullif(sum(total_deliveries), 0) as exception_rate,
  sum(delivery_cost) / nullif(sum(total_deliveries), 0) as cost_per_delivery
from daily_metrics
group by metric_date, market, delivery_mode;

-- 2. Refresh reliability by dataset.
select
  dataset_name,
  count(*) as refresh_attempts,
  avg(case when status = 'Success' then 1 else 0 end) as refresh_success_rate,
  sum(case when status <> 'Success' then 1 else 0 end) as failed_runs
from refresh_runs
group by dataset_name
order by failed_runs desc;

-- 3. Failed validation checks needing analyst review.
select
  check_date,
  check_type,
  check_name,
  severity,
  affected_rows,
  owner
from quality_checks
where status = 'Fail'
order by
  case severity when 'Critical' then 1 when 'High' then 2 when 'Medium' then 3 else 4 end,
  affected_rows desc;

-- 4. Metric definitions not ready for self service.
select
  metric_id,
  metric_name,
  business_owner,
  certification_status,
  documentation_complete,
  last_reviewed
from metric_definitions
where documentation_complete <> 'Yes'
   or certification_status = 'In review';

-- 5. Open stakeholder requests by report.
select
  linked_report,
  stakeholder_team,
  priority,
  count(*) as open_requests,
  avg(age_days) as avg_age_days
from stakeholder_requests
where status <> 'Closed'
group by linked_report, stakeholder_team, priority
order by open_requests desc, avg_age_days desc;
