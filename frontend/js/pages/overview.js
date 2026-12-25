import { API_ENDPOINTS, apiGet } from "../api.js";
import { state } from "../state.js";
import {
    advisoryBanner,
    createDarkChart,
    kpiCard,
    priorityBadge
} from "../components.js";

let charts = [];
let refreshTimer = null;

function destroyCharts() {
    while (charts.length) {
        charts.pop()?.destroy();
    }
}

export function render() {
    return `
        <div id="ovAlertContainer"></div>

        <!-- KPI Summary Grid (6 Cards) -->
        <section class="row g-3 mb-4" id="ovKpiGrid">
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Total Resources", value: "--", sub: "Loading...", icon: "server" })}</div>
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Average CPU", value: "--", sub: "Loading...", icon: "cpu", accent: "text-info" })}</div>
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Average RAM", value: "--", sub: "Loading...", icon: "memory-stick", accent: "text-primary" })}</div>
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Recommendations", value: "--", sub: "Current rule checks", icon: "sparkles", accent: "text-warning" })}</div>
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Potential Savings", value: "--", sub: "Unified / Illustrative", icon: "dollar-sign", accent: "text-success" })}</div>
            <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Workload Classes", value: "--", sub: "Azure KMeans V5.1", icon: "layers", accent: "text-info" })}</div>
        </section>

        <!-- Resource Utilization Charts -->
        <section class="row g-3 mb-4">
            <div class="col-12 col-lg-4">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">CPU Utilization by VM</h2>
                        <span class="cm-badge badge-info">Live Simulator</span>
                    </div>
                    <div class="chart-container"><canvas id="ovCpuChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-4">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">RAM Utilization by VM</h2>
                        <span class="cm-badge badge-violet">Live Simulator</span>
                    </div>
                    <div class="chart-container"><canvas id="ovRamChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-4">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">Disk Utilization by VM</h2>
                        <span class="cm-badge badge-success">Live Simulator</span>
                    </div>
                    <div class="chart-container"><canvas id="ovDiskChart"></canvas></div>
                </div>
            </div>
        </section>

        <!-- Resource Health + Recent Recommendations + AI Preview -->
        <section class="row g-3">
            <div class="col-12 col-xl-4">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">Resource Health Summary</h2>
                        <span class="text-muted-cm xsmall" id="ovHealthTotal">--</span>
                    </div>
                    <div class="chart-container-sm mb-3">
                        <canvas id="ovHealthChart"></canvas>
                    </div>
                    <div id="ovHealthCounts" class="d-flex justify-content-between small border-top pt-3" style="border-color: var(--border-color) !important;">
                        <span>Loading health counts...</span>
                    </div>
                </div>
            </div>

            <div class="col-12 col-xl-4">
                <div class="cm-card h-100 d-flex flex-column">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">Recent Recommendations</h2>
                        <a href="#optimization" class="small text-decoration-none">View all</a>
                    </div>
                    <div id="ovRecentRecs" class="d-flex flex-column gap-2 flex-grow-1">
                        <div class="text-muted-cm small">Loading recommendations...</div>
                    </div>
                    <div class="text-muted-cm xsmall mt-3">Advisory only · No automatic infrastructure changes.</div>
                </div>
            </div>

            <div class="col-12 col-xl-4">
                <div class="cm-card-elevated h-100 d-flex flex-column">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">AI Intelligence Preview</h2>
                        <span class="cm-badge badge-violet">Groq AI</span>
                    </div>
                    <div id="ovAiPreviewBox" class="p-3 rounded-3 mb-3 flex-grow-1 small text-muted-cm" style="background: var(--bg-main); border: 1px dashed var(--border-color); max-height: 190px; overflow-y: auto;">
                        AI endpoints are never called automatically. Click <strong>Generate Preview</strong> or open <strong>AI Overview</strong> to run an on-demand report.
                    </div>
                    <div class="d-flex gap-2 flex-wrap">
                        <button id="ovGenAiBtn" type="button" class="btn-cm-primary">
                            <i data-lucide="sparkles" class="icon-xs"></i> Generate Preview
                        </button>
                        <a href="#ai-overview" class="btn-cm-secondary text-decoration-none">
                            <i data-lucide="file-text" class="icon-xs"></i> Full AI Overview
                        </a>
                    </div>
                </div>
            </div>
        </section>
    `;
}

export function init() {
    let isDisposed = false;

    async function loadData() {
        const alertEl = document.getElementById("ovAlertContainer");
        const notices = [];

        const [dashRes, unifiedRes] = await Promise.allSettled([
            apiGet(API_ENDPOINTS.dashboard),
            apiGet(API_ENDPOINTS.unifiedOptimization)
        ]);

        if (isDisposed) return;

        if (dashRes.status === "rejected") {
            if (alertEl) {
                alertEl.innerHTML = advisoryBanner(
                    `<strong>Dashboard API Error:</strong> ${dashRes.reason?.message || "Unable to reach /api/dashboard."}`,
                    "warning"
                );
                if (window.lucide) window.lucide.createIcons();
            }
            return;
        }

        const dash = dashRes.value || {};
        const resources = Array.isArray(dash.resources) ? dash.resources : [];
        const optimization = dash.optimization || {};
        const recs = Array.isArray(optimization.recommendations) ? optimization.recommendations : [];

        state.knownResources = resources;

        const avgCpu = resources.length
            ? (resources.reduce((s, r) => s + Number(r.cpu_utilization || 0), 0) / resources.length).toFixed(1) + "%"
            : "--";
        const avgRam = resources.length
            ? (resources.reduce((s, r) => s + Number(r.ram_utilization || 0), 0) / resources.length).toFixed(1) + "%"
            : "--";

        const unified = unifiedRes.status === "fulfilled" ? unifiedRes.value : null;
        if (unifiedRes.status === "rejected") {
            notices.push(`Unified optimization unavailable (${unifiedRes.reason?.message || "error"}).`);
        } else if (!unified || !unified.analysis) {
            notices.push("Unified optimization endpoint (/api/optimization/unified) returned no payload from backend; displaying /api/dashboard metrics.");
        }

        const savingsVal = unified?.analysis?.estimated_monthly_savings_usd !== undefined
            ? `$${Number(unified.analysis.estimated_monthly_savings_usd).toFixed(2)}`
            : "N/A";
        const workloadVal = unified?.workload_intelligence
            ? `${unified.workload_intelligence.classified ?? 0} / ${unified.workload_intelligence.total_resources ?? 0}`
            : "N/A";

        if (alertEl) {
            alertEl.innerHTML = notices.length
                ? advisoryBanner(notices.join(" "), "info")
                : "";
        }

        const kpiGrid = document.getElementById("ovKpiGrid");
        if (kpiGrid) {
            kpiGrid.innerHTML = `
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Total Resources", value: dash.total_resources ?? resources.length, sub: "Simulator VMs", icon: "server" })}</div>
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Average CPU", value: avgCpu, sub: "Current snapshot", icon: "cpu", accent: "text-info" })}</div>
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Average RAM", value: avgRam, sub: "Current snapshot", icon: "memory-stick", accent: "text-primary" })}</div>
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Recommendations", value: optimization.total_recommendations ?? recs.length, sub: "Rule-based checks", icon: "sparkles", accent: "text-warning" })}</div>
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Potential Savings", value: savingsVal, sub: unified?.analysis ? "Illustrative / mo" : "Unified API unavailable", icon: "dollar-sign", accent: "text-success" })}</div>
                <div class="col-12 col-sm-6 col-xl-4 col-xxl-2">${kpiCard({ label: "Workload Classes", value: workloadVal, sub: "Azure KMeans V5.1", icon: "layers", accent: "text-info" })}</div>
            `;
        }

        // Health Counts
        const healthy = resources.filter((r) => r.status === "Healthy").length;
        const underutilized = resources.filter((r) => r.status === "Underutilized").length;
        const highUsage = resources.filter((r) => r.status === "High Usage").length;

        const healthTotalEl = document.getElementById("ovHealthTotal");
        if (healthTotalEl) healthTotalEl.textContent = `${resources.length} VMs`;

        const healthCountsEl = document.getElementById("ovHealthCounts");
        if (healthCountsEl) {
            healthCountsEl.innerHTML = `
                <span><span class="status-dot status-dot-green d-inline-block me-1"></span> Healthy: <strong>${healthy}</strong></span>
                <span><span class="status-dot status-dot-amber d-inline-block me-1"></span> Underutilized: <strong>${underutilized}</strong></span>
                <span><span class="status-dot status-dot-red d-inline-block me-1"></span> High Usage: <strong>${highUsage}</strong></span>
            `;
        }

        // Recent Recommendations
        const recsEl = document.getElementById("ovRecentRecs");
        if (recsEl) {
            if (recs.length === 0) {
                recsEl.innerHTML = `<div class="text-muted-cm small">No current optimization recommendations. All resources passed rule checks.</div>`;
            } else {
                recsEl.innerHTML = recs.slice(0, 3).map((r) => `
                    <div class="p-3 rounded-3" style="background: var(--bg-elevated); border: 1px solid var(--border-color);">
                        <div class="d-flex justify-content-between align-items-center mb-1 gap-2">
                            <span class="fw-semibold small">${r.vm_name} (${r.vm_id})</span>
                            ${priorityBadge(r.severity)}
                        </div>
                        <div class="text-muted-cm small">${r.recommendation}</div>
                    </div>
                `).join("");
            }
        }

        // Charts
        destroyCharts();
        const labels = resources.map((r) => r.id);

        charts.push(
            createDarkChart("ovCpuChart", {
                type: "bar",
                data: {
                    labels,
                    datasets: [{
                        label: "CPU %",
                        data: resources.map((r) => Number(r.cpu_utilization || 0)),
                        backgroundColor: "#3B82F6",
                        borderRadius: 5
                    }]
                },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("ovRamChart", {
                type: "bar",
                data: {
                    labels,
                    datasets: [{
                        label: "RAM %",
                        data: resources.map((r) => Number(r.ram_utilization || 0)),
                        backgroundColor: "#8B5CF6",
                        borderRadius: 5
                    }]
                },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("ovDiskChart", {
                type: "bar",
                data: {
                    labels,
                    datasets: [{
                        label: "Disk %",
                        data: resources.map((r) => Number(r.disk_utilization || 0)),
                        backgroundColor: "#22C55E",
                        borderRadius: 5
                    }]
                },
                options: { scales: { y: { max: 100 } } }
            }),
            createDarkChart("ovHealthChart", {
                type: "doughnut",
                data: {
                    labels: ["Healthy", "Underutilized", "High Usage"],
                    datasets: [{
                        data: [healthy, underutilized, highUsage],
                        backgroundColor: ["#22C55E", "#F59E0B", "#EF4444"],
                        borderWidth: 0
                    }]
                },
                options: { scales: false, cutout: "68%" }
            })
        );

        if (window.lucide) window.lucide.createIcons();
    }

    // On-demand AI Overview Preview
    const aiBtn = document.getElementById("ovGenAiBtn");
    const aiBox = document.getElementById("ovAiPreviewBox");
    aiBtn?.addEventListener("click", async () => {
        if (!aiBox || !aiBtn) return;
        aiBtn.disabled = true;
        aiBox.textContent = "Generating AI Overview via Groq...";
        try {
            const res = await apiGet(API_ENDPOINTS.aiOverview, { timeoutMs: 45000 });
            const report = res?.result?.report || "No report text returned.";
            aiBox.textContent = report.slice(0, 600) + (report.length > 600 ? "..." : "");
        } catch (err) {
            aiBox.innerHTML = `<span class="text-danger">AI Overview unavailable: ${err.message}</span>`;
        } finally {
            aiBtn.disabled = false;
        }
    });

    loadData();
    refreshTimer = setInterval(loadData, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
        destroyCharts();
    };
}
