import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, createDarkChart, kpiCard, renderSafeMarkdown } from "../components.js";

let charts = [];
let refreshTimer = null;

function destroyCharts() {
    while (charts.length) charts.pop()?.destroy();
}

export function render() {
    return `
        ${advisoryBanner(
            `<strong>Illustrative Pricing Notice:</strong> CloudMind currently uses illustrative pricing estimates (<code>cost_optimizer.py</code>), <strong>not actual AWS billing data</strong>. Savings require at least 7 days of monitoring history to be eligible for review.`,
            "warning"
        )}

        <div id="costAlertContainer"></div>

        <div class="row g-3 mb-4" id="costKpiGrid">
            <div class="col-12 col-md-4">${kpiCard({ label: "Estimated Monthly Cost", value: "--", sub: "Loading...", icon: "credit-card" })}</div>
            <div class="col-12 col-md-4">${kpiCard({ label: "Potential Monthly Savings", value: "--", sub: "Loading...", icon: "trending-down", accent: "text-success" })}</div>
            <div class="col-12 col-md-4">${kpiCard({ label: "Potential Annual Savings", value: "--", sub: "Loading...", icon: "piggy-bank", accent: "text-info" })}</div>
        </div>

        <div class="row g-3 mb-4">
            <div class="col-12 col-lg-5">
                <div class="cm-card h-100">
                    <h2 class="section-title mb-3">Estimated Cost Distribution (USD/mo)</h2>
                    <div class="chart-container-sm"><canvas id="costDistChart"></canvas></div>
                </div>
            </div>

            <div class="col-12 col-lg-7">
                <div class="cm-card h-100">
                    <h2 class="section-title mb-3">Resource-Level Cost Breakdown</h2>
                    <div class="table-responsive">
                        <table class="table cm-table">
                            <thead>
                                <tr>
                                    <th>VM</th>
                                    <th>Opportunity</th>
                                    <th>Est. Cost</th>
                                    <th>Est. Savings</th>
                                    <th>Confidence</th>
                                </tr>
                            </thead>
                            <tbody id="costTableBody">
                                <tr><td colspan="5" class="text-center py-4 text-muted-cm">Loading cost analysis...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>

        <!-- On-Demand AI Cost Intelligence & Report -->
        <div class="row g-3">
            <div class="col-12 col-lg-6">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                        <div>
                            <h2 class="section-title">AI Cost Intelligence</h2>
                            <div class="text-muted-cm xsmall">Illustrative estimates · Groq on demand</div>
                        </div>
                        <button id="btnAiCostIntel" class="btn-cm-primary" type="button">
                            <i data-lucide="sparkles" class="icon-xs"></i> Analyze Costs
                        </button>
                    </div>
                    <div id="aiCostIntelBody" class="p-3 rounded-3 small text-muted-cm" style="background: var(--bg-main); border: 1px dashed var(--border-color); max-height: 380px; overflow-y: auto;">
                        Click <strong>Analyze Costs</strong> to invoke <code>GET /api/ai/cost-intelligence</code> on demand.
                    </div>
                </div>
            </div>

            <div class="col-12 col-lg-6">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                        <div>
                            <h2 class="section-title">AI Cost Report</h2>
                            <div class="text-muted-cm xsmall">Illustrative estimates · Groq on demand</div>
                        </div>
                        <button id="btnAiCostReport" class="btn-cm-secondary" type="button">
                            <i data-lucide="file-text" class="icon-xs"></i> Generate Report
                        </button>
                    </div>
                    <div id="aiCostReportBody" class="p-3 rounded-3 small text-muted-cm" style="background: var(--bg-main); border: 1px dashed var(--border-color); max-height: 380px; overflow-y: auto;">
                        Click <strong>Generate Report</strong> to invoke <code>GET /api/ai/cost-report</code> on demand.
                    </div>
                </div>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let intelRunning = false;
    let reportRunning = false;

    async function loadCostData() {
        const alertEl = document.getElementById("costAlertContainer");
        const kpiGrid = document.getElementById("costKpiGrid");
        const tbody = document.getElementById("costTableBody");

        try {
            const res = await apiGet(API_ENDPOINTS.costOptimization);
            if (isDisposed) return;

            const analysis = res?.analysis || {};
            const recs = Array.isArray(analysis.recommendations) ? analysis.recommendations : [];

            if (kpiGrid) {
                kpiGrid.innerHTML = `
                    <div class="col-12 col-md-4">${kpiCard({ label: "Estimated Monthly Cost", value: `$${Number(analysis.total_monthly_cost_usd || 0).toFixed(2)}`, sub: `${analysis.total_vms_analyzed ?? 0} VMs · Illustrative`, icon: "credit-card" })}</div>
                    <div class="col-12 col-md-4">${kpiCard({ label: "Potential Monthly Savings", value: `$${Number(analysis.potential_monthly_savings_usd || 0).toFixed(2)}`, sub: "Illustrative estimate", icon: "trending-down", accent: "text-success" })}</div>
                    <div class="col-12 col-md-4">${kpiCard({ label: "Potential Annual Savings", value: `$${Number(analysis.potential_annual_savings_usd || 0).toFixed(2)}`, sub: "Projected 12-month estimate", icon: "piggy-bank", accent: "text-info" })}</div>
                `;
            }

            destroyCharts();
            if (recs.length > 0) {
                charts.push(
                    createDarkChart("costDistChart", {
                        type: "bar",
                        data: {
                            labels: recs.map((r) => r.vm_id),
                            datasets: [{
                                label: "Estimated Monthly USD",
                                data: recs.map((r) => Number(r.current_monthly_cost_usd || 0)),
                                backgroundColor: "#3B82F6",
                                borderRadius: 6
                            }]
                        }
                    })
                );
            }

            if (tbody) {
                if (recs.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-muted-cm">No cost optimization opportunities found yet (insufficient history or optimal usage).</td></tr>`;
                } else {
                    tbody.innerHTML = recs.map((r) => `
                        <tr>
                            <td class="fw-semibold">${r.vm_name} <span class="text-muted-cm xsmall">(${r.vm_id})</span></td>
                            <td>${r.opportunity}</td>
                            <td>$${Number(r.current_monthly_cost_usd || 0).toFixed(2)}/mo</td>
                            <td class="text-success">$${Number(r.estimated_monthly_savings_usd || 0).toFixed(2)}/mo</td>
                            <td><span class="cm-badge badge-neutral">${r.confidence || "Unknown"}</span></td>
                        </tr>
                    `).join("");
                }
            }

            if (alertEl) alertEl.innerHTML = "";
            if (window.lucide) window.lucide.createIcons();
        } catch (err) {
            if (alertEl) {
                alertEl.innerHTML = advisoryBanner(`<strong>Cost API Error:</strong> ${err.message}`, "warning");
                if (window.lucide) window.lucide.createIcons();
            }
            if (tbody) {
                tbody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-danger">${err.message}</td></tr>`;
            }
        }
    }

    const intelBtn = document.getElementById("btnAiCostIntel");
    const intelBody = document.getElementById("aiCostIntelBody");
    intelBtn?.addEventListener("click", async () => {
        if (intelRunning || !intelBtn || !intelBody) return;
        intelRunning = true;
        intelBtn.disabled = true;
        intelBody.innerHTML = `<span class="spinner-border spinner-border-sm text-info me-2"></span>Generating AI Cost Intelligence via Groq...`;
        try {
            const res = await apiGet(API_ENDPOINTS.aiCostIntelligence, { timeoutMs: 45000 });
            if (isDisposed) return;
            const analysis = res?.result?.analysis;
            if (!res?.result?.success || !analysis) {
                throw new Error(res?.result?.error || "Empty cost intelligence response.");
            }
            intelBody.innerHTML = `<div class="markdown-body">${renderSafeMarkdown(analysis)}</div>`;
        } catch (err) {
            if (!isDisposed) {
                intelBody.innerHTML = `<span class="text-danger">AI Cost Intelligence unavailable: ${err.message}</span>`;
            }
        } finally {
            intelRunning = false;
            intelBtn.disabled = false;
        }
    });

    const reportBtn = document.getElementById("btnAiCostReport");
    const reportBody = document.getElementById("aiCostReportBody");
    reportBtn?.addEventListener("click", async () => {
        if (reportRunning || !reportBtn || !reportBody) return;
        reportRunning = true;
        reportBtn.disabled = true;
        reportBody.innerHTML = `<span class="spinner-border spinner-border-sm text-info me-2"></span>Generating AI Cost Report via Groq...`;
        try {
            const res = await apiGet(API_ENDPOINTS.aiCostReport, { timeoutMs: 45000 });
            if (isDisposed) return;
            const report = res?.result?.report;
            if (!res?.result?.success || !report) {
                throw new Error(res?.result?.error || "Empty cost report response.");
            }
            reportBody.innerHTML = `<div class="markdown-body">${renderSafeMarkdown(report)}</div>`;
        } catch (err) {
            if (!isDisposed) {
                reportBody.innerHTML = `<span class="text-danger">AI Cost Report unavailable: ${err.message}</span>`;
            }
        } finally {
            reportRunning = false;
            reportBtn.disabled = false;
        }
    });

    loadCostData();
    refreshTimer = setInterval(loadCostData, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
        destroyCharts();
    };
}
