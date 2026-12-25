import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, createDarkChart, kpiCard } from "../components.js";

let charts = [];

function destroyCharts() {
    while (charts.length) charts.pop()?.destroy();
}

export function render() {
    return `
        ${advisoryBanner(
            `<strong>Model Scope & Limitation:</strong> The workload clustering model (CloudMind V5.1 KMeans) was trained on an <strong>Azure CPU dataset</strong> and is applied to CloudMind simulated workloads. Classification results are advisory and may not generalize perfectly to other infrastructure sources. <strong>AWS classification is not available.</strong>`,
            "warning"
        )}

        <div id="wlAlertContainer"></div>

        <div class="row g-3 mb-4" id="wlKpiGrid">
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Classified Workloads", value: "--", sub: "Loading...", icon: "cpu" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Stable Low-CPU", value: "--", sub: "Low CPU variability", icon: "check-circle", accent: "text-success" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Bursty / Variable", value: "--", sub: "Significant fluctuations", icon: "zap", accent: "text-warning" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Insufficient History", value: "--", sub: "Min 10 CPU readings", icon: "clock", accent: "text-muted-cm" })}</div>
        </div>

        <div class="row g-3 mb-4">
            <div class="col-12 col-lg-5">
                <div class="cm-card h-100">
                    <h2 class="section-title mb-3">Workload Distribution</h2>
                    <div class="chart-container-sm"><canvas id="wlDistChart"></canvas></div>
                </div>
            </div>
            <div class="col-12 col-lg-7">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h2 class="section-title">Model Metadata</h2>
                        <span class="cm-badge badge-violet">V5.1 KMeans</span>
                    </div>
                    <div class="row g-3 small">
                        <div class="col-6">
                            <div class="text-muted-cm xsmall">Training Dataset</div>
                            <div class="fw-semibold">Azure CPU Dataset</div>
                        </div>
                        <div class="col-6">
                            <div class="text-muted-cm xsmall">Silhouette Score</div>
                            <div class="fw-semibold" id="wlSilhouette">0.756559</div>
                        </div>
                        <div class="col-6">
                            <div class="text-muted-cm xsmall">Minimum Readings</div>
                            <div class="fw-semibold">10 valid CPU measurements</div>
                        </div>
                        <div class="col-6">
                            <div class="text-muted-cm xsmall">AWS Classification</div>
                            <div class="fw-semibold text-warning">Not Available</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="cm-card">
            <h2 class="section-title mb-3">Individual VM Classification Details</h2>
            <div class="table-responsive">
                <table class="table cm-table">
                    <thead>
                        <tr>
                            <th>VM ID</th>
                            <th>Status / Profile</th>
                            <th>Cluster</th>
                            <th>CPU Std / CV</th>
                            <th>5m Trend</th>
                            <th>Advisory Recommendation</th>
                        </tr>
                    </thead>
                    <tbody id="wlTableBody">
                        <tr><td colspan="6" class="text-center py-4 text-muted-cm">Loading workload classifications...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;

    async function loadWorkloads() {
        const alertEl = document.getElementById("wlAlertContainer");
        const kpiGrid = document.getElementById("wlKpiGrid");
        const tbody = document.getElementById("wlTableBody");

        try {
            // Try unified first, then per-VM endpoint for simulator VMs
            const [unifiedRes, resourcesRes] = await Promise.allSettled([
                apiGet(API_ENDPOINTS.unifiedOptimization),
                apiGet(API_ENDPOINTS.resources)
            ]);

            if (isDisposed) return;

            let results = [];
            const unified = unifiedRes.status === "fulfilled" ? unifiedRes.value : null;

            if (unified?.workload_intelligence?.results) {
                results = unified.workload_intelligence.results;
            } else if (resourcesRes.status === "fulfilled") {
                const vms = resourcesRes.value?.resources || [];
                const perVm = await Promise.allSettled(
                    vms.map((vm) => apiGet(API_ENDPOINTS.workloadIntelligence(vm.id)))
                );
                if (isDisposed) return;

                results = perVm
                    .filter((p) => p.status === "fulfilled" && p.value?.success && p.value?.workload_intelligence)
                    .map((p) => p.value.workload_intelligence);
            } else {
                throw new Error("Unable to load simulator VM list for workload classification.");
            }

            const classified = results.filter((r) => r.status === "classified");
            const stable = classified.filter((r) => r.workload_profile === "stable_low_cpu").length;
            const bursty = classified.filter((r) => r.workload_profile === "bursty_variable").length;
            const insufficient = results.filter((r) => r.status === "insufficient_history").length;

            if (kpiGrid) {
                kpiGrid.innerHTML = `
                    <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Classified Workloads", value: `${classified.length} / ${results.length}`, sub: "Simulator VMs", icon: "cpu" })}</div>
                    <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Stable Low-CPU", value: stable, sub: "Low CPU variability", icon: "check-circle", accent: "text-success" })}</div>
                    <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Bursty / Variable", value: bursty, sub: "Significant fluctuations", icon: "zap", accent: "text-warning" })}</div>
                    <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Insufficient History", value: insufficient, sub: "Min 10 CPU readings", icon: "clock", accent: "text-muted-cm" })}</div>
                `;
            }

            destroyCharts();
            charts.push(
                createDarkChart("wlDistChart", {
                    type: "doughnut",
                    data: {
                        labels: ["Stable Low-CPU", "Bursty / Variable", "Insufficient History"],
                        datasets: [{
                            data: [stable, bursty, insufficient],
                            backgroundColor: ["#22C55E", "#F59E0B", "#64748B"],
                            borderWidth: 0
                        }]
                    },
                    options: { scales: false, cutout: "66%" }
                })
            );

            if (tbody) {
                if (results.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-muted-cm">No workload classification results returned.</td></tr>`;
                } else {
                    tbody.innerHTML = results.map((r) => {
                        if (r.status !== "classified") {
                            return `
                                <tr>
                                    <td class="fw-semibold">${r.vm_id}</td>
                                    <td><span class="cm-badge badge-neutral">insufficient_history</span></td>
                                    <td>--</td>
                                    <td>--</td>
                                    <td>--</td>
                                    <td class="text-muted-cm">${r.message || "At least 10 valid CPU measurements are required."}</td>
                                </tr>
                            `;
                        }
                        const f = r.features || {};
                        const badgeCls = r.workload_profile === "bursty_variable" ? "badge-warning" : "badge-success";
                        return `
                            <tr>
                                <td class="fw-semibold">${r.vm_id}</td>
                                <td><span class="cm-badge ${badgeCls}">${r.workload_profile}</span></td>
                                <td>Cluster ${r.cluster}</td>
                                <td>${Number(f.cpu_std || 0).toFixed(2)}% / ${Number(f.cpu_cv || 0).toFixed(2)}</td>
                                <td>${Number(f.cpu_trend || 0).toFixed(2)}%</td>
                                <td class="text-muted-cm">${r.recommendation || r.description || "--"}</td>
                            </tr>
                        `;
                    }).join("");
                }
            }

            if (window.lucide) window.lucide.createIcons();
        } catch (err) {
            if (alertEl) {
                alertEl.innerHTML = advisoryBanner(`<strong>Workload Intelligence Error:</strong> ${err.message}`, "warning");
                if (window.lucide) window.lucide.createIcons();
            }
            if (tbody) {
                tbody.innerHTML = `<tr><td colspan="6" class="text-center py-4 text-danger">${err.message}</td></tr>`;
            }
        }
    }

    loadWorkloads();

    return () => {
        isDisposed = true;
        destroyCharts();
    };
}
