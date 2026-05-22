import csv
import json
import math
import random
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
ANALYSIS_DIR = ROOT / "analysis"

random.seed(4217)

MARKETS = [
    ("Central Florida", "Southeast", 1.12),
    ("Atlanta Metro", "Southeast", 1.06),
    ("Dallas Fort Worth", "South Central", 1.10),
    ("Charlotte", "Southeast", 0.96),
    ("Chicago Metro", "Midwest", 1.02),
    ("Phoenix", "West", 0.93),
    ("Denver", "Mountain", 0.89),
    ("Seattle", "West", 0.86),
]

MODES = [
    ("Same day courier", 1.18, 0.42),
    ("Scheduled appointment", 0.91, 0.18),
    ("Parcel overflow", 1.07, 0.31),
    ("Two person delivery", 1.22, 0.46),
    ("Fleet transfer", 0.84, 0.20),
]

BUSINESS_LINES = ["Retail", "Grocery", "Industrial", "Furniture", "Healthcare"]

EXCEPTION_TYPES = [
    ("Traffic delay", 0.29),
    ("Weather delay", 0.14),
    ("Missing product", 0.18),
    ("Courier defect", 0.16),
    ("Failed delivery attempt", 0.13),
    ("Incorrect address", 0.10),
]

REPORTING_ASSETS = [
    ("PBI001", "Delivery Promise Scorecard", "Operations", "Certified", "Daily", 0.83),
    ("PBI002", "Exception Control Tower", "Transportation", "Certified", "Hourly", 0.92),
    ("PBI003", "Carrier Cost and SLA Review", "Finance", "Promoted", "Daily", 0.78),
    ("PBI004", "Customer Delivery Experience", "Sales", "Promoted", "Daily", 0.68),
    ("PBI005", "Market Launch Readiness", "Marketing", "In review", "Weekly", 0.51),
    ("PBI006", "Self Service Logistics Metrics", "IT", "In review", "Daily", 0.57),
    ("PBI007", "Fulfillment Node Health", "Operations", "Certified", "Hourly", 0.81),
    ("PBI008", "Delivery Mode Mix", "Transportation", "Promoted", "Daily", 0.74),
]

METRICS = [
    ("MET001", "On Time Delivery Rate", "delivered_on_time / completed_deliveries", "Operations", "Certified"),
    ("MET002", "Exception Rate", "deliveries_with_exception / total_deliveries", "Transportation", "Certified"),
    ("MET003", "Cost Per Delivery", "delivery_cost / total_deliveries", "Finance", "Certified"),
    ("MET004", "Failed Attempt Rate", "failed_attempts / total_deliveries", "Operations", "Promoted"),
    ("MET005", "Mode Match Rate", "orders_matched_to_recommended_mode / total_orders", "Transportation", "Promoted"),
    ("MET006", "Refresh Success Rate", "successful_refreshes / attempted_refreshes", "IT", "Certified"),
    ("MET007", "Definition Coverage", "metrics_with_owner_and_logic / active_metrics", "Analytics", "In review"),
    ("MET008", "Stakeholder SLA", "requests_closed_within_sla / closed_requests", "Analytics", "In review"),
    ("MET009", "Self Service Adoption", "self_service_report_views / total_report_views", "Analytics", "Promoted"),
    ("MET010", "Validation Pass Rate", "passed_quality_checks / total_quality_checks", "IT", "Certified"),
]


def ensure_dirs():
    DATA_DIR.mkdir(exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def weighted_choice(items):
    total = sum(weight for _, weight in items)
    pick = random.uniform(0, total)
    upto = 0
    for value, weight in items:
        upto += weight
        if upto >= pick:
            return value
    return items[-1][0]


def pct(value):
    return round(value * 100, 1)


def currency(value):
    return "$" + format(round(value), ",")


def generate_daily_metrics():
    rows = []
    start = date(2026, 1, 1)
    for day_index in range(120):
        current = start + timedelta(days=day_index)
        weekday_factor = 1.08 if current.weekday() in (0, 4) else 1.0
        for market, region, market_factor in MARKETS:
            for mode, mode_factor, exception_factor in MODES:
                base_volume = 520 * market_factor * mode_factor * weekday_factor
                volume = max(80, int(random.gauss(base_volume, base_volume * 0.12)))
                exception_rate = min(0.115, max(0.018, random.gauss(0.038 * mode_factor + exception_factor * 0.028, 0.012)))
                failed_attempt_rate = min(0.055, max(0.006, random.gauss(0.014 * mode_factor + exception_factor * 0.010, 0.006)))
                on_time_rate = min(0.992, max(0.888, random.gauss(0.972 - exception_rate * 0.62 - failed_attempt_rate * 0.35, 0.009)))
                cost_per_delivery = max(7.5, random.gauss(14.2 * mode_factor * (1 + exception_rate), 1.35))
                wismo_contacts = int(volume * max(0.005, random.gauss(exception_rate * 0.42, 0.004)))
                rows.append(
                    {
                        "metric_date": current.isoformat(),
                        "market": market,
                        "region": region,
                        "delivery_mode": mode,
                        "business_line": random.choice(BUSINESS_LINES),
                        "total_deliveries": volume,
                        "on_time_deliveries": int(volume * on_time_rate),
                        "delivery_exceptions": int(volume * exception_rate),
                        "failed_attempts": int(volume * failed_attempt_rate),
                        "wismo_contacts": wismo_contacts,
                        "delivery_cost": round(volume * cost_per_delivery, 2),
                        "mode_match_rate": round(min(0.995, max(0.79, random.gauss(0.93 - exception_factor * 0.03, 0.025))), 4),
                    }
                )
    return rows


def generate_reporting_assets():
    rows = []
    for asset_id, name, owner, certification, cadence, adoption in REPORTING_ASSETS:
        rows.append(
            {
                "asset_id": asset_id,
                "report_name": name,
                "business_owner": owner,
                "certification_status": certification,
                "refresh_cadence": cadence,
                "self_service_adoption": round(adoption, 2),
                "open_requests": random.randint(3, 19),
                "metric_count": random.randint(8, 24),
                "documentation_score": random.randint(62, 96) if certification == "Certified" else random.randint(42, 82),
            }
        )
    return rows


def generate_refresh_runs():
    rows = []
    start = date(2026, 3, 1)
    datasets = [
        ("DS001", "Delivery Performance Semantic Model", "Hourly", 0.978),
        ("DS002", "Exception Events Incremental Refresh", "Hourly", 0.954),
        ("DS003", "Carrier Cost Mart", "Daily", 0.962),
        ("DS004", "Customer Experience Extract", "Daily", 0.947),
        ("DS005", "Market Launch Workbook", "Weekly", 0.935),
        ("DS006", "Metric Definitions SharePoint Sync", "Daily", 0.982),
    ]
    for day_index in range(84):
        current = start + timedelta(days=day_index)
        for dataset_id, dataset_name, cadence, success_base in datasets:
            attempts = 8 if cadence == "Hourly" else 1
            if cadence == "Weekly" and current.weekday() != 0:
                attempts = 0
            for attempt in range(attempts):
                success = random.random() < success_base
                row_count = random.randint(15000, 420000) if success else random.randint(0, 5000)
                duration = max(2, random.gauss(17 if cadence == "Hourly" else 38, 9))
                rows.append(
                    {
                        "refresh_date": current.isoformat(),
                        "dataset_id": dataset_id,
                        "dataset_name": dataset_name,
                        "cadence": cadence,
                        "attempt_number": attempt + 1,
                        "status": "Success" if success else "Failed",
                        "duration_minutes": round(duration, 1),
                        "rows_loaded": row_count,
                        "failure_reason": "" if success else random.choice(["Gateway timeout", "Schema drift", "Credential expired", "Source latency"]),
                    }
                )
    return rows


def generate_quality_checks():
    rows = []
    check_templates = [
        ("Q001", "On time rate between 0 and 100 percent", "Range"),
        ("Q002", "Completed deliveries not below on time deliveries", "Reconciliation"),
        ("Q003", "Exception category required when exception flag is true", "Completeness"),
        ("Q004", "Cost per delivery is positive", "Range"),
        ("Q005", "Metric owner and business definition populated", "Documentation"),
        ("Q006", "Dataset refresh completed before report publish", "Freshness"),
        ("Q007", "Market and mode keys match semantic model", "Referential"),
        ("Q008", "Daily delivery volume variance inside control band", "Anomaly"),
    ]
    start = date(2026, 3, 1)
    for day_index in range(84):
        current = start + timedelta(days=day_index)
        for check_id, check_name, check_type in check_templates:
            affected_rows = 0
            severity = "Info"
            status = "Pass"
            if random.random() < {"Range": 0.03, "Reconciliation": 0.04, "Completeness": 0.08, "Documentation": 0.11, "Freshness": 0.07, "Referential": 0.04, "Anomaly": 0.09}[check_type]:
                affected_rows = random.randint(12, 9500)
                status = "Fail"
                severity = random.choice(["Medium", "High", "High", "Critical"])
            rows.append(
                {
                    "check_date": current.isoformat(),
                    "check_id": check_id,
                    "check_name": check_name,
                    "check_type": check_type,
                    "status": status,
                    "severity": severity,
                    "affected_rows": affected_rows,
                    "owner": random.choice(["Analytics", "IT", "Operations", "Transportation"]),
                }
            )
    return rows


def generate_metric_definitions():
    rows = []
    for metric_id, metric_name, formula, owner, certification in METRICS:
        rows.append(
            {
                "metric_id": metric_id,
                "metric_name": metric_name,
                "business_definition": formula,
                "business_owner": owner,
                "certification_status": certification,
                "dax_measure": metric_name.replace(" ", "") + " = DIVIDE([Numerator], [Denominator])",
                "source_dataset": random.choice(["Delivery Performance Semantic Model", "Exception Events Incremental Refresh", "Carrier Cost Mart"]),
                "documentation_complete": "Yes" if certification == "Certified" or random.random() > 0.25 else "No",
                "last_reviewed": (date(2026, 5, 1) - timedelta(days=random.randint(1, 70))).isoformat(),
            }
        )
    return rows


def generate_stakeholder_requests():
    rows = []
    request_types = ["New visual", "Metric definition", "Data issue", "Access request", "Ad hoc analysis", "Refresh investigation"]
    priorities = ["Low", "Medium", "High", "Critical"]
    start = date(2026, 3, 1)
    for i in range(1, 181):
        opened = start + timedelta(days=random.randint(0, 82))
        priority = random.choices(priorities, weights=[0.18, 0.42, 0.31, 0.09])[0]
        status = random.choices(["Closed", "In progress", "Backlog"], weights=[0.62, 0.25, 0.13])[0]
        age_days = (date(2026, 5, 23) - opened).days if status != "Closed" else random.randint(1, 14)
        rows.append(
            {
                "request_id": f"REQ{i:03d}",
                "opened_date": opened.isoformat(),
                "request_type": random.choice(request_types),
                "stakeholder_team": random.choice(["Operations", "Transportation", "Sales", "Marketing", "Finance", "IT"]),
                "priority": priority,
                "status": status,
                "age_days": age_days,
                "linked_report": random.choice(REPORTING_ASSETS)[1],
                "summary": random.choice(
                    [
                        "Clarify exception denominator",
                        "Add market filter to recurring report",
                        "Investigate refresh delay",
                        "Validate cost allocation variance",
                        "Document self service metric",
                        "Add failed attempt drilldown",
                    ]
                ),
            }
        )
    return rows


def generate_recommended_actions(priority_queue, refresh_summary, metric_readiness):
    actions = []
    for i, row in enumerate(priority_queue[:14], start=1):
        actions.append(
            {
                "action_id": f"ACT{i:03d}",
                "workstream": "Reporting priority",
                "owner": row["owner"],
                "recommendation": f"Validate {row['market']} {row['delivery_mode']} KPI logic before next operating review",
                "expected_outcome": "Reduce recurring stakeholder follow up and improve SLA trust",
                "effort": random.choice(["S", "M", "M", "L"]),
                "status": random.choice(["Ready", "Ready", "Queued", "In progress"]),
            }
        )
    offset = len(actions)
    for i, row in enumerate(refresh_summary[:6], start=1):
        actions.append(
            {
                "action_id": f"ACT{offset + i:03d}",
                "workstream": "Refresh reliability",
                "owner": "IT",
                "recommendation": f"Add validation alerting for {row['dataset_name']}",
                "expected_outcome": "Shorten failed refresh investigation cycle",
                "effort": random.choice(["S", "M"]),
                "status": random.choice(["Ready", "Queued"]),
            }
        )
    offset = len(actions)
    for i, row in enumerate(metric_readiness[:5], start=1):
        actions.append(
            {
                "action_id": f"ACT{offset + i:03d}",
                "workstream": "Self service readiness",
                "owner": row["business_owner"],
                "recommendation": f"Complete owner, DAX, and definition review for {row['metric_name']}",
                "expected_outcome": "Move metric closer to certified self service use",
                "effort": "S",
                "status": "Ready",
            }
        )
    return actions


def build_outputs(daily_rows, assets, refresh_runs, checks, metrics, requests):
    grouped = defaultdict(lambda: defaultdict(float))
    for row in daily_rows:
        key = (row["market"], row["region"], row["delivery_mode"])
        grouped[key]["deliveries"] += int(row["total_deliveries"])
        grouped[key]["on_time"] += int(row["on_time_deliveries"])
        grouped[key]["exceptions"] += int(row["delivery_exceptions"])
        grouped[key]["failed_attempts"] += int(row["failed_attempts"])
        grouped[key]["wismo"] += int(row["wismo_contacts"])
        grouped[key]["cost"] += float(row["delivery_cost"])
        grouped[key]["mode_match_sum"] += float(row["mode_match_rate"]) * int(row["total_deliveries"])

    priority_queue = []
    for (market, region, mode), values in grouped.items():
        deliveries = values["deliveries"]
        on_time_rate = values["on_time"] / deliveries
        exception_rate = values["exceptions"] / deliveries
        failed_attempt_rate = values["failed_attempts"] / deliveries
        cost_per_delivery = values["cost"] / deliveries
        mode_match_rate = values["mode_match_sum"] / deliveries
        trust_gap = (1 - on_time_rate) * 100 + exception_rate * 80 + failed_attempt_rate * 120 + max(0, cost_per_delivery - 14) * 1.8
        volume_weight = math.log(deliveries, 10)
        priority_score = round(trust_gap * volume_weight + (1 - mode_match_rate) * 45, 2)
        priority_queue.append(
            {
                "market": market,
                "region": region,
                "delivery_mode": mode,
                "total_deliveries": int(deliveries),
                "on_time_rate": round(on_time_rate, 4),
                "exception_rate": round(exception_rate, 4),
                "failed_attempt_rate": round(failed_attempt_rate, 4),
                "cost_per_delivery": round(cost_per_delivery, 2),
                "mode_match_rate": round(mode_match_rate, 4),
                "priority_score": priority_score,
                "owner": "Transportation" if "courier" in mode.lower() or "delivery" in mode.lower() else "Operations",
                "recommended_action": "Validate metric logic and create drillthrough" if priority_score > 40 else "Monitor in weekly reporting",
            }
        )
    priority_queue.sort(key=lambda item: item["priority_score"], reverse=True)

    refresh_grouped = defaultdict(lambda: {"attempts": 0, "success": 0, "duration": 0.0, "failures": defaultdict(int), "rows": 0})
    for row in refresh_runs:
        bucket = refresh_grouped[row["dataset_name"]]
        bucket["attempts"] += 1
        bucket["success"] += 1 if row["status"] == "Success" else 0
        bucket["duration"] += float(row["duration_minutes"])
        bucket["rows"] += int(row["rows_loaded"])
        if row["failure_reason"]:
            bucket["failures"][row["failure_reason"]] += 1

    refresh_summary = []
    for dataset_name, values in refresh_grouped.items():
        attempts = values["attempts"]
        failures = attempts - values["success"]
        top_reason = max(values["failures"].items(), key=lambda x: x[1])[0] if failures else ""
        refresh_summary.append(
            {
                "dataset_name": dataset_name,
                "attempts": attempts,
                "success_rate": round(values["success"] / attempts, 4),
                "failed_runs": failures,
                "avg_duration_minutes": round(values["duration"] / attempts, 1),
                "rows_loaded": int(values["rows"]),
                "top_failure_reason": top_reason,
                "risk_level": "High" if failures >= 12 else "Medium" if failures >= 5 else "Low",
            }
        )
    refresh_summary.sort(key=lambda item: (item["risk_level"] == "High", item["failed_runs"]), reverse=True)

    quality_grouped = defaultdict(lambda: {"runs": 0, "fails": 0, "affected": 0, "critical": 0})
    for row in checks:
        bucket = quality_grouped[row["check_type"]]
        bucket["runs"] += 1
        if row["status"] == "Fail":
            bucket["fails"] += 1
            bucket["affected"] += int(row["affected_rows"])
            bucket["critical"] += 1 if row["severity"] == "Critical" else 0

    quality_summary = []
    for check_type, values in quality_grouped.items():
        quality_summary.append(
            {
                "check_type": check_type,
                "check_runs": values["runs"],
                "failed_checks": values["fails"],
                "pass_rate": round(1 - values["fails"] / values["runs"], 4),
                "affected_rows": values["affected"],
                "critical_failures": values["critical"],
            }
        )
    quality_summary.sort(key=lambda item: item["failed_checks"], reverse=True)

    metric_readiness = []
    for metric in metrics:
        documentation_points = 35 if metric["documentation_complete"] == "Yes" else 12
        cert_points = {"Certified": 35, "Promoted": 24, "In review": 14}[metric["certification_status"]]
        age = (date(2026, 5, 23) - date.fromisoformat(metric["last_reviewed"])).days
        review_points = max(0, 30 - age * 0.42)
        readiness = round(documentation_points + cert_points + review_points, 1)
        metric_readiness.append({**metric, "readiness_score": readiness, "review_age_days": age})
    metric_readiness.sort(key=lambda item: item["readiness_score"])

    open_requests = [row for row in requests if row["status"] != "Closed"]
    critical_requests = [row for row in open_requests if row["priority"] in ("High", "Critical")]
    closed_requests = [row for row in requests if row["status"] == "Closed"]
    within_sla = [row for row in closed_requests if int(row["age_days"]) <= 7]

    total_deliveries = sum(int(row["total_deliveries"]) for row in daily_rows)
    total_on_time = sum(int(row["on_time_deliveries"]) for row in daily_rows)
    total_exceptions = sum(int(row["delivery_exceptions"]) for row in daily_rows)
    total_cost = sum(float(row["delivery_cost"]) for row in daily_rows)
    failed_checks = sum(1 for row in checks if row["status"] == "Fail")
    summary = {
        "total_deliveries": total_deliveries,
        "on_time_rate": round(total_on_time / total_deliveries, 4),
        "exception_rate": round(total_exceptions / total_deliveries, 4),
        "cost_per_delivery": round(total_cost / total_deliveries, 2),
        "refresh_success_rate": round(sum(1 for row in refresh_runs if row["status"] == "Success") / len(refresh_runs), 4),
        "validation_pass_rate": round(1 - failed_checks / len(checks), 4),
        "open_stakeholder_requests": len(open_requests),
        "critical_open_requests": len(critical_requests),
        "stakeholder_sla_rate": round(len(within_sla) / max(1, len(closed_requests)), 4),
        "certified_metric_count": sum(1 for row in metrics if row["certification_status"] == "Certified"),
        "report_asset_count": len(assets),
        "self_service_avg": round(sum(float(row["self_service_adoption"]) for row in assets) / len(assets), 4),
        "top_priority": priority_queue[0],
    }

    return priority_queue, refresh_summary, quality_summary, metric_readiness, summary


def write_analysis_docs(summary):
    findings = f"""# Executive Findings

## What I analyzed

This artifact joins synthetic delivery operating metrics, Power BI style reporting assets, semantic metric definitions, refresh history, data quality checks, and stakeholder requests for a last-mile logistics reporting portfolio.

## Findings

- The modeled portfolio covers {summary['total_deliveries']:,} deliveries across eight markets and five delivery modes.
- On time delivery is {pct(summary['on_time_rate'])}% and the exception rate is {pct(summary['exception_rate'])}%, which makes delivery reliability the main executive KPI.
- Refresh success is {pct(summary['refresh_success_rate'])}% and validation pass rate is {pct(summary['validation_pass_rate'])}%, so reporting trust is measurable instead of anecdotal.
- The highest priority queue item is {summary['top_priority']['market']} / {summary['top_priority']['delivery_mode']} with a priority score of {summary['top_priority']['priority_score']}.
- There are {summary['open_stakeholder_requests']} open stakeholder requests, including {summary['critical_open_requests']} high or critical requests.

## Recommendation

Use the priority queue to decide which reporting issues need SQL validation, metric documentation, or dashboard updates before expanding self service BI.
"""
    (ANALYSIS_DIR / "executive_findings.md").write_text(findings)

    plan = """# Analysis Plan

## Objective

Create a reporting operations workbench for last-mile logistics BI support. The goal is to show how an analyst can maintain Power BI reports, validate SQL-backed metrics, document semantic logic, and prioritize stakeholder requests.

## Steps

1. Build a synthetic operating dataset at market, mode, date, report, dataset, check, metric, and request grains.
2. Aggregate delivery reliability KPIs by market and delivery mode.
3. Score priority using on time risk, exception risk, failed attempt risk, cost pressure, mode match, and volume.
4. Summarize refresh reliability by dataset and identify failure patterns.
5. Summarize validation check pass rates and affected rows by quality dimension.
6. Score metric readiness using documentation completeness, certification status, and review freshness.
7. Convert the outputs into an executive cockpit, data quality triage view, and semantic model readiness view.
"""
    (ANALYSIS_DIR / "analysis_plan.md").write_text(plan)

    methodology = """# Methodology

## Synthetic data design

The data is synthetic because real delivery, report usage, and internal refresh logs are private. The structure mirrors common last-mile logistics and BI operations patterns: market and mode delivery performance, exception categories, dataset refresh attempts, validation checks, semantic metric definitions, report assets, and stakeholder requests.

## Priority score

The reporting priority score combines delivery reliability risk, exception risk, failed attempt risk, cost pressure, mode match gap, and delivery volume. Higher scores indicate areas where a dashboard issue or unclear metric could create higher operational noise.

## Metric readiness score

Metric readiness combines documentation completeness, certification status, and review freshness. Lower scores indicate measures that need owner review before they should be promoted for self service.
"""
    (ANALYSIS_DIR / "methodology.md").write_text(methodology)

    dax = """# Power BI Measure Catalog

| Measure | DAX pattern | Purpose |
|---|---|---|
| On Time Delivery Rate | `DIVIDE([On Time Deliveries], [Completed Deliveries])` | Measures delivery promise reliability. |
| Exception Rate | `DIVIDE([Delivery Exceptions], [Total Deliveries])` | Tracks operational exceptions by market and mode. |
| Failed Attempt Rate | `DIVIDE([Failed Attempts], [Total Deliveries])` | Identifies customer-impacting delivery failures. |
| Cost Per Delivery | `DIVIDE([Delivery Cost], [Total Deliveries])` | Gives Finance and Operations a unit-cost KPI. |
| Refresh Success Rate | `DIVIDE([Successful Refreshes], [Refresh Attempts])` | Measures dataset reliability for recurring reports. |
| Validation Pass Rate | `DIVIDE([Passed Checks], [Total Checks])` | Tracks quality control performance. |
| Self Service Adoption | `DIVIDE([Self Service Views], [Total Report Views])` | Shows whether users can answer questions without analyst intervention. |
| Stakeholder SLA Rate | `DIVIDE([Requests Closed In SLA], [Closed Requests])` | Measures responsiveness of BI support. |
"""
    (ANALYSIS_DIR / "power_bi_measure_catalog.md").write_text(dax)

    sql = """-- SQL checks for a last-mile logistics BI reporting portfolio.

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
"""
    (ANALYSIS_DIR / "sql_checks.sql").write_text(sql)


def write_readmes(summary):
    data_readme = """# Data Notes

All datasets are synthetic and are generated by `scripts/score_operating_data.py`.

The data is shaped like a last-mile logistics BI environment where analysts support recurring Power BI reporting, SQL validation, refresh monitoring, metric documentation, and stakeholder requests.

The generator creates:

- Daily delivery metrics by date, market, region, delivery mode, and business line.
- Power BI style reporting assets with owners, certification status, refresh cadence, adoption, and documentation scores.
- Dataset refresh runs with success status, duration, rows loaded, and failure reasons.
- Data quality checks with pass or fail outcomes, severity, affected rows, and owner.
- Semantic metric definitions with business logic, DAX-style measure patterns, certification status, and review dates.
- Stakeholder reporting requests with priority, age, status, linked report, and summary.
- Recommended actions derived from reporting priority, refresh reliability, and metric readiness.
"""
    (DATA_DIR / "README.md").write_text(data_readme)

    dictionary = """# Data Dictionary

| Table | Grain | Purpose |
|---|---|---|
| `daily_metrics.csv` | Date x market x delivery mode | Delivery volume, on time performance, exceptions, failed attempts, customer contacts, cost, and mode match. |
| `reporting_assets.csv` | Power BI report | Report ownership, certification, refresh cadence, adoption, open requests, metric count, and documentation score. |
| `refresh_runs.csv` | Dataset refresh attempt | Refresh success, duration, rows loaded, cadence, and failure reason. |
| `quality_checks.csv` | Validation check run | Data quality check status, severity, affected rows, and owner. |
| `metric_definitions.csv` | Semantic metric | Business definition, DAX-style measure pattern, owner, certification, documentation status, and last review date. |
| `stakeholder_requests.csv` | Reporting request | Business team, request type, priority, status, age, linked report, and summary. |
| `recommended_actions.csv` | Analyst action | Recommended BI support action, owner, expected outcome, effort, and status. |
| `analysis/outputs/priority_queue.csv` | Market x mode | Ranked reporting priority based on delivery risk, exception risk, cost pressure, mode match gap, and volume. |
| `analysis/outputs/refresh_quality_summary.csv` | Dataset | Refresh reliability summary by semantic model or source extract. |
| `analysis/outputs/quality_check_summary.csv` | Quality check type | Validation pass rates, failed checks, affected rows, and critical failures. |
| `analysis/outputs/metric_readiness.csv` | Semantic metric | Metric documentation and self service readiness score. |
| `analysis/outputs/app_payload.json` | App payload | Curated JSON used by the static workbench. |
"""
    (ROOT / "data_dictionary.md").write_text(dictionary)

    readme = f"""# Last Mile Logistics BI Reporting Workbench

This project is a multi-surface BI reporting operations workbench for a last-mile delivery orchestration platform. It shows how an analyst can maintain executive Power BI reporting, validate SQL-backed metrics, monitor refresh and data quality issues, document semantic definitions, and prioritize stakeholder requests.

![Executive operations cockpit](docs/images/cockpit.png)

**Executive operations cockpit:** Summarizes delivery reliability, exception rate, unit cost, refresh health, validation health, and the top market and delivery mode combinations that need reporting review.

![Refresh and data quality triage](docs/images/quality-triage.png)

**Refresh and data quality triage:** Ranks dataset refresh failures, validation check failures, affected rows, and ownership so reporting issues can be investigated before business reviews.

![Semantic model and self service readiness](docs/images/semantic-readiness.png)

**Semantic model and self service readiness:** Tracks metric definitions, certification status, documentation gaps, request backlog, and recommended actions needed to make reporting safer for self service.

## What This Project Demonstrates

- Power BI style reporting portfolio maintenance across certified and promoted reports.
- SQL validation logic for delivery KPIs, refresh reliability, quality checks, semantic metrics, and stakeholder requests.
- Documentation discipline for metric definitions, DAX-style measures, datasets, owners, and self service readiness.
- Process improvement through a ranked action queue that reduces manual follow up and improves recurring report trust.

## Data

All data is synthetic and generated by `scripts/score_operating_data.py`. Real delivery, report usage, refresh logs, and stakeholder request data are private, so this artifact models the structure of a last-mile logistics BI environment without representing any real company performance.

The synthetic generator creates daily delivery metrics by market and delivery mode, Power BI style reporting assets, dataset refresh attempts, validation checks, semantic metric definitions, stakeholder reporting requests, and analyst action recommendations. Rates and distributions are shaped around common last-mile operations patterns: high on time delivery targets, low but meaningful exception rates, delivery mode cost differences, refresh failures from source latency or schema drift, and documentation gaps that affect self service BI.

Current generated portfolio summary:

- {summary['total_deliveries']:,} modeled deliveries.
- {pct(summary['on_time_rate'])}% on time delivery rate.
- {pct(summary['exception_rate'])}% exception rate.
- {currency(summary['cost_per_delivery'])} cost per delivery.
- {pct(summary['refresh_success_rate'])}% refresh success rate.
- {pct(summary['validation_pass_rate'])}% validation pass rate.

## Role Relevance

This artifact is built for a junior data analyst or BI analyst role focused on Power BI reporting, SQL analysis, dashboard maintenance, documentation, data quality, stakeholder support, and self service enablement. It emphasizes the operational work behind trusted dashboards, not just the visual layer.

## Project Structure

- `index.html`, `src/app.js`, `src/styles.css`: Static BI workbench with three distinct reporting surfaces.
- `data/`: Synthetic source-style CSVs.
- `analysis/outputs/`: Scored outputs and app payload.
- `analysis/sql_checks.sql`: SQL examples for validating recurring reporting logic.
- `analysis/power_bi_measure_catalog.md`: DAX-style measure catalog.
- `analysis/executive_findings.md`: Short analyst summary.
- `data_dictionary.md`: Table grains and field purpose.

## Scope

This project does not connect to a live warehouse, Power BI tenant, or production delivery system. It is a portfolio artifact that demonstrates how reporting data could be structured, validated, documented, and translated into stakeholder-ready BI operations decisions.

## Run Locally

```bash
npm run analyze
npm run start
```
"""
    (ROOT / "README.md").write_text(readme)


def write_outputs(priority_queue, refresh_summary, quality_summary, metric_readiness, summary):
    write_csv(
        OUTPUT_DIR / "priority_queue.csv",
        priority_queue,
        [
            "market",
            "region",
            "delivery_mode",
            "total_deliveries",
            "on_time_rate",
            "exception_rate",
            "failed_attempt_rate",
            "cost_per_delivery",
            "mode_match_rate",
            "priority_score",
            "owner",
            "recommended_action",
        ],
    )
    write_csv(
        OUTPUT_DIR / "refresh_quality_summary.csv",
        refresh_summary,
        ["dataset_name", "attempts", "success_rate", "failed_runs", "avg_duration_minutes", "rows_loaded", "top_failure_reason", "risk_level"],
    )
    write_csv(
        OUTPUT_DIR / "quality_check_summary.csv",
        quality_summary,
        ["check_type", "check_runs", "failed_checks", "pass_rate", "affected_rows", "critical_failures"],
    )
    write_csv(
        OUTPUT_DIR / "metric_readiness.csv",
        metric_readiness,
        [
            "metric_id",
            "metric_name",
            "business_definition",
            "business_owner",
            "certification_status",
            "dax_measure",
            "source_dataset",
            "documentation_complete",
            "last_reviewed",
            "readiness_score",
            "review_age_days",
        ],
    )
    payload = {
        "summary": summary,
        "priorityQueue": priority_queue[:12],
        "refreshSummary": refresh_summary,
        "qualitySummary": quality_summary,
        "metricReadiness": metric_readiness,
    }
    (OUTPUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2))
    (OUTPUT_DIR / "app_payload.json").write_text(json.dumps(payload, indent=2))


def main():
    ensure_dirs()
    daily_rows = generate_daily_metrics()
    assets = generate_reporting_assets()
    refresh_runs = generate_refresh_runs()
    checks = generate_quality_checks()
    metrics = generate_metric_definitions()
    requests = generate_stakeholder_requests()

    priority_queue, refresh_summary, quality_summary, metric_readiness, summary = build_outputs(
        daily_rows, assets, refresh_runs, checks, metrics, requests
    )
    actions = generate_recommended_actions(priority_queue, refresh_summary, metric_readiness)

    write_csv(
        DATA_DIR / "daily_metrics.csv",
        daily_rows,
        [
            "metric_date",
            "market",
            "region",
            "delivery_mode",
            "business_line",
            "total_deliveries",
            "on_time_deliveries",
            "delivery_exceptions",
            "failed_attempts",
            "wismo_contacts",
            "delivery_cost",
            "mode_match_rate",
        ],
    )
    write_csv(
        DATA_DIR / "reporting_assets.csv",
        assets,
        [
            "asset_id",
            "report_name",
            "business_owner",
            "certification_status",
            "refresh_cadence",
            "self_service_adoption",
            "open_requests",
            "metric_count",
            "documentation_score",
        ],
    )
    write_csv(
        DATA_DIR / "refresh_runs.csv",
        refresh_runs,
        ["refresh_date", "dataset_id", "dataset_name", "cadence", "attempt_number", "status", "duration_minutes", "rows_loaded", "failure_reason"],
    )
    write_csv(
        DATA_DIR / "quality_checks.csv",
        checks,
        ["check_date", "check_id", "check_name", "check_type", "status", "severity", "affected_rows", "owner"],
    )
    write_csv(
        DATA_DIR / "metric_definitions.csv",
        metrics,
        [
            "metric_id",
            "metric_name",
            "business_definition",
            "business_owner",
            "certification_status",
            "dax_measure",
            "source_dataset",
            "documentation_complete",
            "last_reviewed",
        ],
    )
    write_csv(
        DATA_DIR / "stakeholder_requests.csv",
        requests,
        ["request_id", "opened_date", "request_type", "stakeholder_team", "priority", "status", "age_days", "linked_report", "summary"],
    )
    write_csv(
        DATA_DIR / "recommended_actions.csv",
        actions,
        ["action_id", "workstream", "owner", "recommendation", "expected_outcome", "effort", "status"],
    )
    write_outputs(priority_queue, refresh_summary, quality_summary, metric_readiness, summary)
    write_analysis_docs(summary)
    write_readmes(summary)

    print("Generated BI reporting workbench data and analysis outputs.")
    print(f"Modeled deliveries: {summary['total_deliveries']:,}")
    print(f"On time rate: {pct(summary['on_time_rate'])}%")
    print(f"Refresh success: {pct(summary['refresh_success_rate'])}%")
    print(f"Top priority: {summary['top_priority']['market']} / {summary['top_priority']['delivery_mode']}")


if __name__ == "__main__":
    main()
