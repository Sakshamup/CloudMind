import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, kpiCard, openDetailModal, priorityBadge } from "../components.js";

let refreshTimer = null;

function formatDuration(seconds) {
    const s = Math.max(0, Number(seconds) || 0);
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const rem = s % 60;
    if (h > 0) return `${h}h ${m}m`;
    if (m > 0) return `${m}m ${rem}s`;
    return `${rem}s`;
}

export function render() {
    return `
        <div id="anomAlertContainer"></div>

        ${advisoryBanner(
            `<strong>ML Anomaly Detection:</strong> Powered by Chronological Isolation Forest + Baseline Deviation with consecutive incident grouping. Signals are advisory and not confirmed infrastructure outages.`
        )}

        <div class="row g-3 mb-4" id="anomKpiGrid">
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Total Incidents", value: "--", sub: "Loading...", icon: "activity" })}</div>
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Critical", value: "--", sub: "CPU/RAM >= 95%", icon: "flame", accent: "text-danger" })}</div>
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "High", value: "--", sub: "CPU/RAM >= 85%", icon: "alert-triangle", accent: "text-warning" })}</div>
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Medium / Low", value: "--", sub: "Minor deviations", icon: "info", accent: "text-info" })}</div>
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Sustained", value: "--", sub: ">= 2 consecutive", icon: "repeat", accent: "text-danger" })}</div>
            <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Transient", value: "--", sub: "Single spike", icon: "zap", accent: "text-warning" })}</div>
        </div>

        <div class="cm-card">
            <div class="d-flex justify-content-between align-items-center flex-wrap gap-3 mb-3">
                <h2 class="section-title">Incident History</h2>
                <select id="anomVmFilter" class="form-select cm-select" style="width:auto;">
                    <option value="all">All VMs</option>
                </select>
            </div>

            <div class="table-responsive">
                <table class="table cm-table align-middle">
                    <thead>
                        <tr>
                            <th>Incident ID</th>
                            <th>VM ID</th>
                            <th>Type</th>
                            <th>Severity</th>
                            <th>Detection Time</th>
                            <th>Duration</th>
                            <th>Measurements</th>
                            <th class="text-end">Details</th>
                        </tr>
                    </thead>
                    <tbody id="anomTableBody">
                        <tr><td colspan="8" class="text-center py-4 text-muted-cm">Loading anomaly incidents...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let incidents = [];

    const filterEl = document.getElementById("anomVmFilter");
    const tbody = document.getElementById("anomTableBody");
    const kpiGrid = document.getElementById("anomKpiGrid");
    const alertEl = document.getElementById("anomAlertContainer");

    function renderRows() {
        const vm = filterEl?.value || "all";
        const rows = vm === "all" ? incidents : incidents.filter((i) => i.vm_id === vm);
        if (!tbody) return;

        if (rows.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" class="text-center py-4 text-muted-cm">No anomaly incidents detected for the selected filter.</td></tr>`;
            return;
        }

        tbody.innerHTML = rows.map((inc) => {
            const started = inc.start_time ? new Date(inc.start_time).toLocaleString() : "Unavailable";
            return `
                <tr>
                    <td class="fw-semibold">${inc.incident_id}</td>
                    <td>${inc.vm_id} <span class="text-muted-cm xsmall">(${inc.vm_name})</span></td>
                    <td><span class="cm-badge ${inc.incident_type === "Sustained" ? "badge-danger" : "badge-warning"}">${inc.incident_type}</span></td>
                    <td>${priorityBadge(inc.severity)}</td>
                    <td class="text-muted-cm">${started}</td>
                    <td>${formatDuration(inc.duration_seconds)}</td>
                    <td>${inc.measurement_count}</td>
                    <td class="text-end">
                        <button class="btn-cm-secondary btn-sm py-1 px-2" data-inc-id="${inc.incident_id}" type="button">Inspect</button>
                    </td>
                </tr>
            `;
        }).join("");

        tbody.querySelectorAll("[data-inc-id]").forEach((btn) => {
            btn.addEventListener("click", () => {
                const inc = incidents.find((x) => x.incident_id === btn.dataset.incId);
                if (!inc) return;
                const ms = inc.measurements || [];
                const peakCpu = ms.length ? Math.max(...ms.map((m) => Number(m.cpu_utilization || 0))).toFixed(1) : "--";
                const peakRam = ms.length ? Math.max(...ms.map((m) => Number(m.ram_utilization || 0))).toFixed(1) : "--";
                openDetailModal(
                    `Incident ${inc.incident_id}`,
                    `
                        <div class="row g-3 mb-3">
                            <div class="col-6 col-md-3"><div class="text-muted-cm xsmall">VM</div><div class="fw-semibold">${inc.vm_name} (${inc.vm_id})</div></div>
                            <div class="col-6 col-md-3"><div class="text-muted-cm xsmall">Severity</div><div>${priorityBadge(inc.severity)}</div></div>
                            <div class="col-6 col-md-3"><div class="text-muted-cm xsmall">Peak CPU</div><div class="fw-semibold">${peakCpu}%</div></div>
                            <div class="col-6 col-md-3"><div class="text-muted-cm xsmall">Peak RAM</div><div class="fw-semibold">${peakRam}%</div></div>
                        </div>
                        <div class="p-3 rounded-3 small text-muted-cm" style="background: var(--bg-main); border: 1px solid var(--border-color);">
                            <div><strong>Type:</strong> ${inc.incident_type} (${inc.measurement_count} measurements)</div>
                            <div><strong>Start:</strong> ${inc.start_time ? new Date(inc.start_time).toLocaleString() : "--"}</div>
                            <div><strong>End:</strong> ${inc.end_time ? new Date(inc.end_time).toLocaleString() : "--"}</div>
                        </div>
                    `
                );
            });
        });
    }

    async function loadAnomalies() {
        try {
            const res = await apiGet(API_ENDPOINTS.anomalies);
            if (isDisposed) return;

            const analysis = res?.analysis || {};
            incidents = Array.isArray(analysis.incidents) ? analysis.incidents : [];

            const critical = incidents.filter((i) => i.severity === "Critical").length;
            const high = incidents.filter((i) => i.severity === "High").length;
            const medLow = incidents.filter((i) => i.severity === "Medium" || i.severity === "Low").length;

            if (kpiGrid) {
                kpiGrid.innerHTML = `
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Total Incidents", value: analysis.total_incidents_detected ?? incidents.length, sub: `${analysis.total_anomalies_detected ?? 0} anomalies`, icon: "activity" })}</div>
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Critical", value: critical, sub: "CPU/RAM >= 95%", icon: "flame", accent: "text-danger" })}</div>
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "High", value: high, sub: "CPU/RAM >= 85%", icon: "alert-triangle", accent: "text-warning" })}</div>
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Medium / Low", value: medLow, sub: "Minor deviations", icon: "info", accent: "text-info" })}</div>
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Sustained", value: analysis.sustained_incidents ?? 0, sub: ">= 2 consecutive", icon: "repeat", accent: "text-danger" })}</div>
                    <div class="col-6 col-md-4 col-xl-2">${kpiCard({ label: "Transient", value: analysis.transient_incidents ?? 0, sub: "Single spike", icon: "zap", accent: "text-warning" })}</div>
                `;
            }

            if (filterEl) {
                const prev = filterEl.value;
                const vmIds = [...new Set(incidents.map((i) => i.vm_id))].sort();
                filterEl.innerHTML = `<option value="all">All VMs</option>` + vmIds.map((id) => `<option value="${id}">${id}</option>`).join("");
                if (vmIds.includes(prev)) filterEl.value = prev;
            }

            if (alertEl) alertEl.innerHTML = "";
            if (window.lucide) window.lucide.createIcons();
            renderRows();
        } catch (err) {
            if (alertEl) {
                alertEl.innerHTML = advisoryBanner(`<strong>Anomaly API Error:</strong> ${err.message}`, "warning");
                if (window.lucide) window.lucide.createIcons();
            }
            if (tbody) {
                tbody.innerHTML = `<tr><td colspan="8" class="text-center py-4 text-danger">${err.message}</td></tr>`;
            }
        }
    }

    filterEl?.addEventListener("change", renderRows);
    loadAnomalies();
    refreshTimer = setInterval(loadAnomalies, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
    };
}
