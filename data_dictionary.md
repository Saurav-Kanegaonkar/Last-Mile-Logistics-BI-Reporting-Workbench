# Data Dictionary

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
