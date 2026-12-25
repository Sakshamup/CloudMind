
let cpuChart = null;
let ramChart = null;

let historicalData = [];


// ==========================================
// LOAD DASHBOARD
// ==========================================

async function loadDashboard() {

    const errorMessage = document.getElementById("errorMessage");

    errorMessage.classList.add("d-none");

    try {

        const response = await fetch("/api/dashboard");

        if (!response.ok) {
            throw new Error("Could not load dashboard data.");
        }

        const data = await response.json();

        const resources = data.resources;
        const optimization = data.optimization;

        updateSummary(resources, optimization);
        updateResourceTable(resources);
        updateRecommendations(optimization.recommendations);

        await loadHistoricalData();
        await loadHistoricalRecommendations();

    } catch (error) {

        errorMessage.textContent =
            "Dashboard error: " + error.message;

        errorMessage.classList.remove("d-none");

        console.error(error);
    }
}


// ==========================================
// LOAD HISTORICAL DATA
// ==========================================

async function loadHistoricalData() {

    const historyInfo = document.getElementById("historyInfo");

    try {

        const response = await fetch("/api/history?limit=1000");

        if (!response.ok) {
            throw new Error("Could not load historical metrics.");
        }

        const data = await response.json();

        historicalData = data.history || [];

        updateVMSelector();

        updateHistoricalCharts();

        historyInfo.textContent =
            `${historicalData.length} historical measurements loaded from Supabase.`;

    } catch (error) {

        historyInfo.textContent =
            "Historical data unavailable: " + error.message;

        console.error(error);
    }
}


// ==========================================
// POPULATE VM DROPDOWN
// ==========================================

function updateVMSelector() {

    const selector = document.getElementById("vmSelector");

    const previousValue = selector.value;

    const vmIds = [
        ...new Set(historicalData.map(item => item.vm_id))
    ].sort();

    if (vmIds.length === 0) {

        selector.innerHTML = `
            <option value="">No historical data available</option>
        `;

        return;
    }

    selector.innerHTML = vmIds.map(id => {

        const vm = historicalData.find(
            item => item.vm_id === id
        );

        return `
            <option value="${id}">
                ${vm.vm_name} (${id})
            </option>
        `;

    }).join("");

    if (vmIds.includes(previousValue)) {
        selector.value = previousValue;
    }
}


// ==========================================
// UPDATE HISTORICAL CHARTS
// ==========================================

function updateHistoricalCharts() {

    const selector = document.getElementById("vmSelector");

    const selectedVM = selector.value;

    const filteredData = historicalData
        .filter(item => item.vm_id === selectedVM)
        .filter(item => item.metric_snapshots?.recorded_at)
        .sort((a, b) => {

            return new Date(a.metric_snapshots.recorded_at) -
                   new Date(b.metric_snapshots.recorded_at);

        });


    updatePerformanceStats(filteredData);


    const labels = filteredData.map(item => {

        const date = new Date(
            item.metric_snapshots.recorded_at
        );

        return date.toLocaleString();

    });


    const cpuValues = filteredData.map(
        item => Number(item.cpu_utilization)
    );

    const ramValues = filteredData.map(
        item => Number(item.ram_utilization)
    );


    if (cpuChart) {
        cpuChart.destroy();
        cpuChart = null;
    }

    if (ramChart) {
        ramChart.destroy();
        ramChart = null;
    }


    if (filteredData.length === 0) {

        document.getElementById("historyInfo").textContent =
            "No historical measurements available for this VM.";

        return;
    }


    cpuChart = createHistoricalChart(
        "cpuChart",
        "CPU Utilization (%)",
        labels,
        cpuValues,
        "#3b82f6"
    );


    ramChart = createHistoricalChart(
        "ramChart",
        "RAM Utilization (%)",
        labels,
        ramValues,
        "#10b981"
    );


    document.getElementById("historyInfo").textContent =
        `${filteredData.length} measurements found for ${selectedVM}.`;
}


// ==========================================
// PERFORMANCE STATISTICS
// ==========================================

function updatePerformanceStats(data) {

    if (data.length === 0) {

        document.getElementById("avgCPU").textContent = "--";
        document.getElementById("peakCPU").textContent = "--";
        document.getElementById("avgRAM").textContent = "--";
        document.getElementById("peakRAM").textContent = "--";

        return;
    }


    const cpuValues = data.map(
        item => Number(item.cpu_utilization)
    );

    const ramValues = data.map(
        item => Number(item.ram_utilization)
    );


    const average = values => {

        return values.reduce(
            (total, value) => total + value,
            0
        ) / values.length;

    };


    document.getElementById("avgCPU").textContent =
        average(cpuValues).toFixed(1) + "%";

    document.getElementById("peakCPU").textContent =
        Math.max(...cpuValues).toFixed(1) + "%";


    document.getElementById("avgRAM").textContent =
        average(ramValues).toFixed(1) + "%";

    document.getElementById("peakRAM").textContent =
        Math.max(...ramValues).toFixed(1) + "%";

}


// ==========================================
// CREATE HISTORICAL LINE CHART
// ==========================================

function createHistoricalChart(
    canvasId,
    label,
    labels,
    values,
    color
) {

    return new Chart(
        document.getElementById(canvasId),
        {
            type: "line",

            data: {

                labels: labels,

                datasets: [{
                    label: label,
                    data: values,
                    borderColor: color,
                    backgroundColor: color + "22",
                    borderWidth: 2,
                    fill: true,
                    tension: 0.3,
                    pointRadius: 3
                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: true,

                interaction: {
                    intersect: false,
                    mode: "index"
                },

                plugins: {

                    legend: {
                        labels: {
                            color: "#d1d5db"
                        }
                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,
                        max: 100,

                        title: {
                            display: true,
                            text: "Utilization (%)",
                            color: "#9ca3af"
                        },

                        ticks: {
                            color: "#9ca3af"
                        },

                        grid: {
                            color: "#253047"
                        }

                    },

                    x: {

                        ticks: {
                            color: "#9ca3af",
                            maxTicksLimit: 8
                        },

                        grid: {
                            display: false
                        }

                    }

                }

            }
        }
    );
}


// ==========================================
// UPDATE SUMMARY CARDS
// ==========================================

function updateSummary(resources, optimization) {

    const healthy = resources.filter(
        vm => vm.status === "Healthy"
    ).length;

    const high = resources.filter(
        vm => vm.status === "High Usage"
    ).length;


    document.getElementById("totalVMs").textContent =
        resources.length;

    document.getElementById("healthyVMs").textContent =
        healthy;

    document.getElementById("highVMs").textContent =
        high;

    document.getElementById("totalRecommendations").textContent =
        optimization.total_recommendations;
}


// ==========================================
// UTILIZATION PROGRESS BARS
// ==========================================

function getProgressBar(value) {

    let color = "#10b981";

    if (value >= 85) {
        color = "#ef4444";
    } else if (value >= 70) {
        color = "#f59e0b";
    }

    return `
        <div class="d-flex align-items-center gap-2">

            <div class="progress flex-grow-1">

                <div
                    class="progress-bar"
                    style="width:${value}%; background:${color}">
                </div>

            </div>

            <span>${value}%</span>

        </div>
    `;
}


// ==========================================
// RESOURCE STATUS BADGES
// ==========================================

function getStatusBadge(status) {

    let className = "healthy";

    if (status === "High Usage") {
        className = "high-usage";
    }

    if (status === "Underutilized") {
        className = "underutilized";
    }

    return `
        <span class="status-badge ${className}">
            ${status}
        </span>
    `;
}


// ==========================================
// UPDATE INFRASTRUCTURE TABLE
// ==========================================

function updateResourceTable(resources) {

    const table = document.getElementById("resourceTable");

    if (resources.length === 0) {

        table.innerHTML = `
            <tr>
                <td colspan="6" class="empty-state">
                    No resources found.
                </td>
            </tr>
        `;

        return;
    }

    table.innerHTML = resources.map(vm => `

        <tr>

            <td>
                <strong>${vm.name}</strong>
                <div class="muted small">${vm.id}</div>
            </td>

            <td>${getProgressBar(vm.cpu_utilization)}</td>

            <td>${getProgressBar(vm.ram_utilization)}</td>

            <td>${getProgressBar(vm.disk_utilization)}</td>

            <td>${vm.network_mbps} Mbps</td>

            <td>${getStatusBadge(vm.status)}</td>

        </tr>

    `).join("");
}


// ==========================================
// CURRENT OPTIMIZATION RECOMMENDATIONS
// ==========================================

function updateRecommendations(recommendations) {

    const container =
        document.getElementById("recommendationList");

    if (recommendations.length === 0) {

        container.innerHTML = `
            <div class="empty-state">
                <div class="fs-3 mb-2">✓</div>

                No optimization recommendations found.

                All resources passed the current rule checks.
            </div>
        `;

        return;
    }

    container.innerHTML = recommendations.map(item => {

        const severityClass = item.severity.toLowerCase();

        return `

            <div class="recommendation">

                <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">

                    <h6 class="mb-0">
                        ${item.vm_name}

                        <span class="muted fw-normal">
                            (${item.vm_id})
                        </span>
                    </h6>

                    <span class="severity-badge ${severityClass}">
                        ${item.severity}
                    </span>

                </div>

                <p class="mt-3 mb-2">
                    <strong>${item.issue}</strong>
                </p>

                <p>${item.recommendation}</p>

                <p>
                    <strong>Reason:</strong>
                    ${item.reason}
                </p>

                <p class="action mb-0">
                    <strong>Suggested action:</strong>
                    ${item.action}
                </p>

            </div>

        `;

    }).join("");
}


// ==========================================
// HISTORICAL OPTIMIZATION RECOMMENDATIONS
// ==========================================


async function loadHistoricalRecommendations() {

    const container = document.getElementById(
        "historicalRecommendationList"
    );

    if (!container) {
        return;
    }

    try {

        const response = await fetch(
            "/api/optimization/historical"
        );

        if (!response.ok) {
            throw new Error(
                "Unable to load historical optimization."
            );
        }

        const result = await response.json();

        const analysis = result.analysis;
        const recommendations = analysis.recommendations || [];

        if (recommendations.length === 0) {

            container.innerHTML = `
                <div class="empty-state">

                    <div class="fs-3 mb-2">✓</div>

                    No historical optimization recommendations yet.

                    <p class="muted small mt-2 mb-0">
                        CloudMind needs at least three historical
                        measurements per VM to generate recommendations.
                    </p>

                </div>
            `;

            return;
        }

        container.innerHTML = recommendations.map(item => {

            let severityClass = "medium";

            if (item.severity === "Critical") {
                severityClass = "critical";
            }

            if (item.severity === "High") {
                severityClass = "high";
            }

            let confidenceClass = "bg-danger";

            if (item.confidence === "High") {
                confidenceClass = "bg-success";
            } else if (item.confidence === "Preliminary") {
                confidenceClass = "bg-warning text-dark";
            }

            const evidence = item.evidence || {};

            const risk = item.risk || "Not assessed";

            return `

                <div class="recommendation mb-3">

                    <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">

                        <h6 class="mb-0">
                            ${item.vm_name}
                            <span class="muted fw-normal">
                                (${item.vm_id})
                            </span>
                        </h6>

                        <span class="severity-badge ${severityClass}">
                            ${item.severity}
                        </span>

                    </div>

                    <hr>

                    <p class="mb-2">
                        <strong>${item.issue}</strong>
                    </p>

                    <p>
                        ${item.recommendation}
                    </p>

                    <p>
                        <strong>Reason:</strong>
                        ${item.reason}
                    </p>

                    <p class="action">
                        <strong>Suggested action:</strong>
                        ${item.action}
                    </p>

                    <hr>

                    <h6>Recommendation Confidence</h6>

                    <div class="mb-2">
                        <span class="badge ${confidenceClass}">
                            ${item.confidence || "Unknown"}
                        </span>
                    </div>

                    <p class="muted small">
                        ${item.confidence_reason || "No confidence explanation available."}
                    </p>

                    <h6 class="mt-3">Historical Evidence</h6>

                    <div class="row g-3">

                        <div class="col-md-3">
                            <div class="stat-label">Average CPU</div>
                            <strong>${evidence.average_cpu ?? "--"}%</strong>
                        </div>

                        <div class="col-md-3">
                            <div class="stat-label">Peak CPU</div>
                            <strong>${evidence.peak_cpu ?? "--"}%</strong>
                        </div>

                        <div class="col-md-3">
                            <div class="stat-label">Average RAM</div>
                            <strong>${evidence.average_ram ?? "--"}%</strong>
                        </div>

                        <div class="col-md-3">
                            <div class="stat-label">Peak RAM</div>
                            <strong>${evidence.peak_ram ?? "--"}%</strong>
                        </div>

                    </div>

                    <hr>

                    <div class="d-flex flex-wrap gap-4">

                        <span>
                            <strong>Monitoring:</strong>
                            ${evidence.monitoring_hours ?? 0} hours
                        </span>

                        <span>
                            <strong>Measurements:</strong>
                            ${item.measurements_analyzed}
                        </span>

                        <span>
                            <strong>Risk:</strong>
                            ${risk}
                        </span>

                    </div>

                </div>

            `;

        }).join("");

    } catch (error) {

        console.error(
            "Historical optimization error:",
            error
        );

        container.innerHTML = `
            <div class="empty-state text-danger">
                Failed to load historical recommendations.
            </div>
        `;
    }
}



// ==========================================
// COST OPTIMIZATION
// ==========================================

async function loadCostOptimization() {

    const monthlyCost = document.getElementById("monthlyCost");
    const monthlySavings = document.getElementById("monthlySavings");
    const annualSavings = document.getElementById("annualSavings");

    const container = document.getElementById("costRecommendationList");

    try {

        const response = await fetch("/api/cost-optimization");

        if (!response.ok) {
            throw new Error("Could not load cost optimization data.");
        }

        const result = await response.json();

        const analysis = result.analysis;


        monthlyCost.textContent =
            "$" + analysis.total_monthly_cost_usd.toFixed(2);

        monthlySavings.textContent =
            "$" + analysis.potential_monthly_savings_usd.toFixed(2);

        annualSavings.textContent =
            "$" + analysis.potential_annual_savings_usd.toFixed(2);


        const recommendations = analysis.recommendations;

        if (recommendations.length === 0) {

            container.innerHTML = `
                <div class="empty-state">
                    No cost optimization opportunities found.
                </div>
            `;

            return;
        }

        container.innerHTML = recommendations.map(item => {

            return `
                <div class="recommendation mb-3">

                    <h6>
                        ${item.vm_name}
                        <span class="muted">(${item.vm_id})</span>
                    </h6>

                    <p class="mb-2">
                        <strong>Average CPU:</strong>
                        ${item.average_cpu_utilization.toFixed(2)}%

                        &nbsp; | &nbsp;

                        <strong>Average RAM:</strong>
                        ${item.average_ram_utilization.toFixed(2)}%
                    </p>

                    <p class="mb-2">
                        <strong>Peak CPU:</strong>
                        ${item.peak_cpu_utilization.toFixed(2)}%

                        &nbsp; | &nbsp;

                        <strong>Peak RAM:</strong>
                        ${item.peak_ram_utilization.toFixed(2)}%
                    </p>

                    <p class="mb-2">
                        <strong>Opportunity:</strong>
                        ${item.opportunity}
                    </p>

                    <p class="text-muted small">
                        Based on ${item.measurements_analyzed}
                        historical measurements.
                    </p>

                    <p class="mb-2">
                        ${item.recommendation}
                    </p>

                    <div class="d-flex flex-wrap gap-4">

                        <span>
                            <strong>Current Cost:</strong>
                            $${item.current_monthly_cost_usd.toFixed(2)}/month
                        </span>

                        <span class="text-success">
                            <strong>Potential Savings:</strong>
                            $${item.estimated_monthly_savings_usd.toFixed(2)}/month
                        </span>

                    </div>

                </div>
            `;

        }).join("");

    } catch (error) {

        console.error("Cost optimization error:", error);

        container.innerHTML = `
            <div class="text-danger">
                Unable to load cost optimization data.
            </div>
        `;
    }
}


// ==========================================
// ANOMALY SEVERITY BADGE
// ==========================================

function getAnomalySeverityBadge(severity) {

    const classes = {
        "Critical": "bg-danger",
        "High": "bg-warning text-dark",
        "Medium": "bg-info text-dark",
        "Low": "bg-success"
    };

    const badgeClass = classes[severity] || "bg-secondary";

    return `
        <span class="badge ${badgeClass}">
            ${severity}
        </span>
    `;
}


// ==========================================
// FORMAT INCIDENT DURATION
// ==========================================

function formatIncidentDuration(seconds) {

    seconds = Math.max(0, Number(seconds) || 0);

    const hours = Math.floor(seconds / 3600);

    const minutes = Math.floor(
        (seconds % 3600) / 60
    );

    const remainingSeconds = seconds % 60;

    if (hours > 0) {
        return `${hours}h ${minutes}m`;
    }

    if (minutes > 0) {
        return `${minutes}m ${remainingSeconds}s`;
    }

    return `${remainingSeconds}s`;
}


// ==========================================
// FORMAT INCIDENT TIMESTAMP
// ==========================================

function formatIncidentTimestamp(timestamp) {

    if (!timestamp) {
        return "Timestamp unavailable";
    }

    const date = new Date(timestamp);

    if (isNaN(date.getTime())) {
        return "Invalid timestamp";
    }

    return date.toLocaleString();
}


// ==========================================
// DISPLAY INCIDENTS
// ==========================================

function updateIncidentMonitoring(analysis) {

    const totalElement =
        document.getElementById("totalIncidents");

    const sustainedElement =
        document.getElementById("sustainedIncidents");

    const transientElement =
        document.getElementById("transientIncidents");

    const incidentList =
        document.getElementById("incidentList");


    const incidents = analysis.incidents || [];


    // Update summary cards

    totalElement.textContent =
        analysis.total_incidents_detected ?? incidents.length;

    sustainedElement.textContent =
        analysis.sustained_incidents ?? 0;

    transientElement.textContent =
        analysis.transient_incidents ?? 0;


    // Handle no incidents

    if (incidents.length === 0) {

        incidentList.innerHTML = `
            <div class="empty-state">

                <div class="fs-3 mb-2">✓</div>

                No incidents detected.

                <p class="muted small mt-2 mb-0">
                    No unusual measurements currently meet
                    the incident detection criteria.
                </p>

            </div>
        `;

        return;
    }


    // Display incident cards

    incidentList.innerHTML = incidents.map(incident => {

        const typeClass =
            incident.incident_type === "Sustained"
                ? "bg-danger"
                : "bg-warning text-dark";


        const measurements = incident.measurements || [];


        const peakCPU = measurements.length
            ? Math.max(
                ...measurements.map(item =>
                    Number(item.cpu_utilization)
                )
            ).toFixed(1)
            : "--";


        const peakRAM = measurements.length
            ? Math.max(
                ...measurements.map(item =>
                    Number(item.ram_utilization)
                )
            ).toFixed(1)
            : "--";


        return `

            <div class="recommendation mb-3">

                <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">

                    <div>

                        <h6 class="mb-1">
                            ${incident.vm_name}
                        </h6>

                        <span class="muted small">
                            ${incident.vm_id}
                        </span>

                    </div>

                    <div class="d-flex gap-2 flex-wrap">

                        <span class="badge ${typeClass}">
                            ${incident.incident_type}
                        </span>

                        ${getAnomalySeverityBadge(incident.severity)}

                    </div>

                </div>


                <hr>


                <div class="row g-3">

                    <div class="col-md-3">

                        <div class="stat-label">
                            Measurements
                        </div>

                        <strong>
                            ${incident.measurement_count}
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            Duration
                        </div>

                        <strong>
                            ${formatIncidentDuration(
                                incident.duration_seconds
                            )}
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            Peak CPU
                        </div>

                        <strong>
                            ${peakCPU}%
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            Peak RAM
                        </div>

                        <strong>
                            ${peakRAM}%
                        </strong>

                    </div>

                </div>


                <hr>


                <div class="small muted">

                    <div class="mb-1">

                        <strong>Incident ID:</strong>
                        ${incident.incident_id}

                    </div>


                    <div class="mb-1">

                        <strong>Started:</strong>
                        ${formatIncidentTimestamp(
                            incident.start_time
                        )}

                    </div>


                    <div>

                        <strong>Last detected:</strong>
                        ${formatIncidentTimestamp(
                            incident.end_time
                        )}

                    </div>

                </div>

            </div>

        `;

    }).join("");

}


// ==========================================
// DISPLAY ANOMALY MEASUREMENTS
// ==========================================

function updateAnomalyList(anomalies) {

    const listElement =
        document.getElementById("anomalyList");


    if (!anomalies || anomalies.length === 0) {

        listElement.innerHTML = `
            <div class="empty-state">

                No anomalies detected, or insufficient
                measurements available.

            </div>
        `;

        return;
    }


    listElement.innerHTML = anomalies.map(anomaly => {

        const recordedAt = formatIncidentTimestamp(
            anomaly.recorded_at
        );


        return `

            <div class="panel mb-3">

                <div class="d-flex justify-content-between flex-wrap gap-2">

                    <h6 class="section-heading">
                        ${anomaly.vm_name} (${anomaly.vm_id})
                    </h6>

                    ${getAnomalySeverityBadge(anomaly.severity)}

                </div>


                <div class="row g-3 mt-1">

                    <div class="col-md-3">

                        <div class="stat-label">
                            CPU Usage
                        </div>

                        <strong>
                            ${anomaly.cpu_utilization}%
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            RAM Usage
                        </div>

                        <strong>
                            ${anomaly.ram_utilization}%
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            CPU Deviation
                        </div>

                        <strong>
                            ${anomaly.cpu_deviation}%
                        </strong>

                    </div>


                    <div class="col-md-3">

                        <div class="stat-label">
                            RAM Deviation
                        </div>

                        <strong>
                            ${anomaly.ram_deviation}%
                        </strong>

                    </div>

                </div>


                <hr>


                <div class="small muted">

                    <div>
                        <strong>Snapshot ID:</strong>
                        ${anomaly.snapshot_id}
                    </div>

                    <div>
                        <strong>Recorded At:</strong>
                        ${recordedAt}
                    </div>

                    <div class="mt-2">
                        <strong>Detection:</strong>
                        ${anomaly.detection_method}
                    </div>

                </div>

            </div>

        `;

    }).join("");

}


// ==========================================
// LOAD ANOMALIES AND INCIDENTS
// ==========================================

async function loadAnomalies() {

    const statusElement =
        document.getElementById("anomalyStatus");

    const analyzedElement =
        document.getElementById("analyzedVMs");

    const waitingElement =
        document.getElementById("waitingVMs");

    const totalElement =
        document.getElementById("totalAnomalies");


    try {

        statusElement.textContent = "Analyzing...";

        const response = await fetch("/api/anomalies");

        if (!response.ok) {
            throw new Error("Failed to fetch anomaly data");
        }

        const result = await response.json();

        const analysis = result.analysis;


        // Update anomaly summary

        analyzedElement.textContent =
            analysis.total_vms_analyzed;

        waitingElement.textContent =
            analysis.total_vms_waiting_for_data;

        totalElement.textContent =
            analysis.total_anomalies_detected;


        // Update status

        if (analysis.total_vms_waiting_for_data > 0) {

            statusElement.textContent = "Collecting data";
            statusElement.className = "badge bg-warning";

        } else {

            statusElement.textContent = "Analysis complete";
            statusElement.className = "badge bg-success";

        }


        // Update incident monitoring

        updateIncidentMonitoring(analysis);


        // Update anomaly measurements

        updateAnomalyList(analysis.anomalies);


    } catch (error) {

        console.error("Anomaly detection error:", error);

        statusElement.textContent = "Unavailable";
        statusElement.className = "badge bg-danger";


        document.getElementById("incidentList").innerHTML = `
            <p class="text-danger mb-0">
                Unable to load incident monitoring data.
            </p>
        `;


        document.getElementById("anomalyList").innerHTML = `
            <p class="text-danger mb-0">
                Unable to load anomaly detection results.
            </p>
        `;

    }

}


// ==========================================
// INITIAL LOAD
// ==========================================

loadAnomalies();

loadCostOptimization();

loadDashboard();


// ==========================================
// AUTOMATIC REFRESH
// ==========================================

setInterval(async () => {

    await loadHistoricalData();

    await loadHistoricalRecommendations();

    await loadCostOptimization();

}, 60000);


setInterval(loadAnomalies, 60000);
