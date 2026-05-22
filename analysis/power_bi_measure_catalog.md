# Power BI Measure Catalog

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
