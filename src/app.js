const state = {
  payload: null,
};

const formatters = {
  integer: new Intl.NumberFormat("en-US"),
  currency: new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }),
  oneDecimal: new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 }),
};

function pct(value) {
  return `${formatters.oneDecimal.format(value * 100)}%`;
}

function money(value) {
  return formatters.currency.format(value);
}

function number(value) {
  return formatters.integer.format(value);
}

function getRiskClass(value) {
  if (value >= 45) return "risk-high";
  if (value >= 35) return "risk-medium";
  return "risk-low";
}

function renderMetrics(summary) {
  const cards = [
    ["Modeled deliveries", number(summary.total_deliveries), "Synthetic operating rows"],
    ["On time delivery", pct(summary.on_time_rate), "Executive service KPI"],
    ["Exception rate", pct(summary.exception_rate), "Delivery risk signal"],
    ["Refresh success", pct(summary.refresh_success_rate), "Dataset reliability"],
    ["Validation pass", pct(summary.validation_pass_rate), "Quality control"],
    ["Open requests", number(summary.open_stakeholder_requests), `${summary.critical_open_requests} high or critical`],
  ];

  document.getElementById("metricGrid").innerHTML = cards.map(([label, value, detail]) => `
    <article class="metric-card">
      <span>${label}</span>
      <strong>${value}</strong>
      <em>${detail}</em>
    </article>
  `).join("");

  const healthScore = Math.round((summary.refresh_success_rate * 0.36 + summary.validation_pass_rate * 0.34 + summary.self_service_avg * 0.30) * 100);
  document.getElementById("portfolioHealth").textContent = `${healthScore}/100 trust score`;
}

function renderPriorityQueue(rows, summary) {
  document.getElementById("priorityRows").innerHTML = rows.map((row) => `
    <tr>
      <td><strong>${row.market}</strong><span>${row.region}</span></td>
      <td>${row.delivery_mode}</td>
      <td><span class="score ${getRiskClass(row.priority_score)}">${row.priority_score}</span></td>
      <td>${pct(row.on_time_rate)}</td>
      <td>${pct(row.exception_rate)}</td>
      <td>${row.owner}</td>
    </tr>
  `).join("");

  const top = summary.top_priority;
  document.getElementById("topPriorityNarrative").innerHTML = `
    <p>The highest priority reporting review is <strong>${top.market}</strong> for <strong>${top.delivery_mode}</strong>. It combines ${number(top.total_deliveries)} deliveries, ${pct(top.on_time_rate)} on time performance, and ${pct(top.exception_rate)} exceptions.</p>
    <p>The next analyst move is to validate the SQL logic, confirm the exception denominator, and add drillthrough context before promoting the report for wider self service use.</p>
    <dl>
      <div><dt>Mode match</dt><dd>${pct(top.mode_match_rate)}</dd></div>
      <div><dt>Cost per delivery</dt><dd>${money(top.cost_per_delivery)}</dd></div>
      <div><dt>Owner</dt><dd>${top.owner}</dd></div>
    </dl>
  `;
}

function renderRefresh(summaryRows) {
  document.getElementById("refreshCards").innerHTML = summaryRows.map((row) => `
    <article class="mini-card">
      <div>
        <strong>${row.dataset_name}</strong>
        <span>${row.attempts} refresh attempts, ${row.failed_runs} failed</span>
      </div>
      <div class="mini-card__metric">
        <b>${pct(row.success_rate)}</b>
        <em>${row.risk_level} risk</em>
      </div>
      <p>${row.top_failure_reason || "No recurring failure reason"} | ${number(row.rows_loaded)} rows loaded</p>
    </article>
  `).join("");
}

function renderQuality(rows) {
  const maxAffected = Math.max(...rows.map((row) => row.affected_rows));
  document.getElementById("qualityBars").innerHTML = rows.map((row) => {
    const width = Math.max(8, Math.round(row.affected_rows / maxAffected * 100));
    return `
      <article class="bar-row">
        <div class="bar-row__label">
          <strong>${row.check_type}</strong>
          <span>${row.failed_checks} failed checks | ${number(row.affected_rows)} affected rows</span>
        </div>
        <div class="bar-track" aria-label="${row.check_type} affected rows">
          <span style="width:${width}%"></span>
        </div>
        <em>${pct(row.pass_rate)} pass</em>
      </article>
    `;
  }).join("");
}

function renderSemantic(rows) {
  document.getElementById("metricReadiness").innerHTML = rows.map((row) => `
    <article class="metric-row">
      <div>
        <strong>${row.metric_name}</strong>
        <span>${row.business_owner} | ${row.source_dataset}</span>
      </div>
      <div class="metric-row__status">
        <b>${row.readiness_score}</b>
        <em>${row.certification_status}</em>
      </div>
      <p>${row.business_definition}</p>
    </article>
  `).join("");
}

function setupTabs() {
  document.querySelectorAll(".tab-button").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".tab-button").forEach((item) => item.classList.remove("active"));
      document.querySelectorAll(".view").forEach((view) => view.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(`${button.dataset.view}View`).classList.add("active");
    });
  });
}

async function init() {
  setupTabs();
  const response = await fetch("analysis/outputs/app_payload.json");
  state.payload = await response.json();
  renderMetrics(state.payload.summary);
  renderPriorityQueue(state.payload.priorityQueue, state.payload.summary);
  renderRefresh(state.payload.refreshSummary);
  renderQuality(state.payload.qualitySummary);
  renderSemantic(state.payload.metricReadiness.slice(0, 8));
}

init().catch((error) => {
  document.body.innerHTML = `<main class="shell"><article class="panel"><h1>Unable to load workbench data</h1><p>${error.message}</p></article></main>`;
});
