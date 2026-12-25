import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, createDarkChart } from "../components.js";

let charts = [];
let refreshTimer = null;

function destroyCharts() {
    while (charts.length) charts.pop()?.destroy();
}

export function render() {
    return `
        <div id="monAlertContainer"></div>

        <!-- Controls + AWS LocalStack Monitoring Status -->
        <div class="row g-3 mb-4">
            <div class="col-12 col-xl-8">
                <div class="cm-card h-100">
                    <div class="row g-3 align-items-end">
                        <div class="col-12 col-md-7">
                            <label class="form-label small text-muted-cm" for="monVmSelect">Virtual Machine / Instance</label>
                            <select id="monVmSelect" class="form-select cm-select">
                                <option value="">Loading historical VMs...</option>
                            </select>
                        </div>
                        <div class="col-12 col-md-5">
                            <label class="form-label small text-muted-cm" for="monWindowSelect">History Window (Records)</label>
                            <select id="monWindowSelect" class="form-select cm-select">
                                <option value="25">Latest 25 records</option>
                                <option value="100">Latest 100 records</option>
                                <option value="500">Latest 500 records</option>
                                <option value="1000" selected>All fetched (up to 1,000)</option>
                            </select>
                        </div>
                    </div>
                </div>
            </div>

            <div class="col-12 col-xl-4">
                <div class="cm-card h-100 d-flex flex-column justify-content-between">
                    <div class="d-flex justify-content-between align-items-center mb-1">
                        <span class="small fw-semibold">AWS LocalStack Monitoring</span>
                        <span class="cm-badge badge-neutral" id="monAwsBadge">Checking...</span>
                    </div>
                    <div class="text-muted-cm xsmall" id="monAwsMeta">
                        Querying /api/aws/monitoring...
                    </div>
                </div>
            </div>
        </div>

        <!-- 4 Metric Charts -->
        <div class="row g-3 mb-4">
            <div class="col-12 col-lg-6">
                <div class="cm-card">
                    <h2 class="section-title mb-3">CPU Utilization Trend (%)</h2>
                    <div class="chart-container"><canvas id="monCpuChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-6">
                <div class="cm-card">
                    <h2 class="section-title mb-3">RAM Utilization Trend (%)</h2>
                    <div class="chart-container"><canvas id="monRamChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-6">
                <div class="cm-card">
                    <h2 class="section-title mb-3">Disk Utilization Trend (%)</h2>
                    <div class="chart-container"><canvas id="monDiskChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-6">
                <div class="cm-card">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">Network Utilization (Mbps)</h2>
                        <span id="monNetNote" class="text-muted-cm xsmall"></span>
                    </div>
                    <div class="chart-container"><canvas id="monNetChart"></canvas></div>
                </div>
            </div>
        </div>

        <!-- Monitoring History Table -->
        <div class="cm-card">
            <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                <h2 class="section-title">Monitoring History Snapshots</h2>
                <span class="text-muted-cm small" id="monHistoryCount">--</span>
            </div>
            <div class="table-responsive">
                <table class="table cm-table">
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>Resource</th>
                            <th>CPU</th>
                            <th>RAM</th>
                            <th>Disk</th>
                            <th>Network</th>
                        </tr>
                    </thead>
                    <tbody id="monTableBody">
                        <tr><td colspan="6" class="text-center py-4 text-muted-cm">Loading history...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let allRecords = [];

    const vmSelect = document.getElementById("monVmSelect");
    const windowSelect = document.getElementById("monWindowSelect");
    const tableBody = document.getElementById("monTableBody");
    const countEl = document.getElementById("monHistoryCount");
    const netNoteEl = document.getElementById("monNetNote");

    function updateChartsAndTable() {
        const selectedKey = vmSelect?.value || "";
        const limit = Number(windowSelect?.value || 1000);

        const vmRecords = allRecords
            .filter((r) => `${r._source}:${r.vm_id}` === selectedKey && r.metric_snapshots?.recorded_at)
            .sort((a, b) => new Date(a.metric_snapshots.recorded_at) - new Date(b.metric_snapshots.recorded_at))
            .slice(-limit);

        if (countEl) {
            countEl.textContent = `${vmRecords.length} measurements displayed`;
        }

        destroyCharts();

        if (vmRecords.length === 0) {
            if (tableBody) {
                tableBody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-muted-cm">No historical measurements available for this selection.</td></tr>`;
            }
            return;
        }

        const labels = vmRecords.map((r) => new Date(r.metric_snapshots.recorded_at).toLocaleString());
        const cpuVals = vmRecords.map((r) => r.cpu_utilization !== null ? Number(r.cpu_utilization) : null);
        const ramVals = vmRecords.map((r) => r.ram_utilization !== null ? Number(r.ram_utilization) : null);
        const diskVals = vmRecords.map((r) => r.disk_utilization !== null ? Number(r.disk_utilization) : null);
        const netVals = vmRecords.map((r) => r.network_mbps !== null && r.network_mbps !== undefined ? Number(r.network_mbps) : null);
        const hasNetwork = netVals.some((v) => v !== null);

        if (netNoteEl) {
            netNoteEl.textContent = hasNetwork ? "" : "Not supplied by source (e.g., AWS LocalStack)";
        }

        charts.push(
            createDarkChart("monCpuChart", {
                type: "line",
                data: { labels, datasets: [{ label: "CPU %", data: cpuVals, borderColor: "#3B82F6", backgroundColor: "rgba(59,130,246,0.15)", fill: true, tension: 0.3 }] },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("monRamChart", {
                type: "line",
                data: { labels, datasets: [{ label: "RAM %", data: ramVals, borderColor: "#8B5CF6", backgroundColor: "rgba(139,92,246,0.15)", fill: true, tension: 0.3 }] },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("monDiskChart", {
                type: "line",
                data: { labels, datasets: [{ label: "Disk %", data: diskVals, borderColor: "#22C55E", backgroundColor: "rgba(34,197,94,0.12)", fill: true, tension: 0.3 }] },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("monNetChart", {
                type: "line",
                data: { labels, datasets: [{ label: hasNetwork ? "Network Mbps" : "Network (Unavailable)", data: netVals, borderColor: "#F59E0B", backgroundColor: "rgba(245,158,11,0.12)", fill: true, tension: 0.3 }] }
            })
        );

        if (tableBody) {
            const latestRows = [...vmRecords].reverse().slice(0, 50);
            tableBody.innerHTML = latestRows.map((r) => `
                <tr>
                    <td class="text-muted-cm">${new Date(r.metric_snapshots.recorded_at).toLocaleString()}</td>
                    <td>${r.vm_name} <span class="text-muted-cm xsmall">(${r.vm_id})</span></td>
                    <td>${r.cpu_utilization !== null && r.cpu_utilization !== undefined ? r.cpu_utilization + "%" : "N/A"}</td>
                    <td>${r.ram_utilization !== null && r.ram_utilization !== undefined ? r.ram_utilization + "%" : "N/A"}</td>
                    <td>${r.disk_utilization !== null && r.disk_utilization !== undefined ? r.disk_utilization + "%" : "N/A"}</td>
                    <td>${r.network_mbps !== null && r.network_mbps !== undefined ? r.network_mbps + " Mbps" : "N/A"}</td>
                </tr>
            `).join("");
        }
    }

    async function loadMonitoring() {
        const alertEl = document.getElementById("monAlertContainer");
        const awsBadge = document.getElementById("monAwsBadge");
        const awsMeta = document.getElementById("monAwsMeta");

        const [simHistRes, awsMonRes, awsHistRes] = await Promise.allSettled([
            apiGet(API_ENDPOINTS.history(1000)),
            apiGet(API_ENDPOINTS.awsMonitoring),
            apiGet(API_ENDPOINTS.awsHistory(1000))
        ]);

        if (isDisposed) return;

        const notices = [];
        const records = [];

        if (simHistRes.status === "fulfilled") {
            const sim = (simHistRes.value?.history || []).map((r) => ({ ...r, _source: "Simulator" }));
            records.push(...sim);
        } else {
            notices.push(`Simulator history failed: ${simHistRes.reason?.message}`);
        }

        if (awsHistRes.status === "fulfilled") {
            const aws = (awsHistRes.value?.history || []).map((r) => ({ ...r, _source: "AWS LocalStack" }));
            records.push(...aws);
        }

        if (awsMonRes.status === "fulfilled") {
            const m = awsMonRes.value || {};
            if (awsBadge) {
                awsBadge.className = m.latest_record_available ? "cm-badge badge-success" : "cm-badge badge-warning";
                awsBadge.textContent = m.latest_record_available ? "Active" : "No Records";
            }
            if (awsMeta) {
                const ts = m.latest_recorded_at ? new Date(m.latest_recorded_at).toLocaleString() : "None";
                awsMeta.textContent = `Interval: ${m.monitoring_interval_seconds ?? 300}s · Latest: ${ts}`;
            }
        } else {
            if (awsBadge) {
                awsBadge.className = "cm-badge badge-danger";
                awsBadge.textContent = "Unavailable";
            }
            if (awsMeta) {
                awsMeta.textContent = awsMonRes.reason?.message || "AWS monitoring unavailable.";
            }
        }

        if (alertEl) {
            alertEl.innerHTML = notices.length ? advisoryBanner(notices.join(" "), "warning") : "";
            if (window.lucide) window.lucide.createIcons();
        }

        allRecords = records;

        if (vmSelect) {
            const prev = vmSelect.value;
            const uniqueKeys = [...new Map(
                records.map((r) => [`${r._source}:${r.vm_id}`, { key: `${r._source}:${r.vm_id}`, label: `[${r._source}] ${r.vm_name} (${r.vm_id})` }])
            ).values()];

            if (uniqueKeys.length === 0) {
                vmSelect.innerHTML = `<option value="">No historical records available</option>`;
            } else {
                vmSelect.innerHTML = uniqueKeys.map((u) => `<option value="${u.key}">${u.label}</option>`).join("");
                if (uniqueKeys.some((u) => u.key === prev)) {
                    vmSelect.value = prev;
                }
            }
        }

        updateChartsAndTable();
    }

    vmSelect?.addEventListener("change", updateChartsAndTable);
    windowSelect?.addEventListener("change", updateChartsAndTable);

    loadMonitoring();
    refreshTimer = setInterval(loadMonitoring, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
        destroyCharts();
    };
}
