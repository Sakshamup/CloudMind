import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, kpiCard, priorityBadge } from "../components.js";

let refreshTimer = null;

export function render() {
    return `
        <div id="optAlertContainer"></div>

        ${advisoryBanner(
            `<strong>Advisory-Only Optimization:</strong> All recommendations are advisory and require human review. CloudMind never performs automatic infrastructure changes.`
        )}

        <div class="row g-3 mb-4" id="optKpiGrid">
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Total Recommendations", value: "--", sub: "Loading...", icon: "sparkles" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Critical / High", value: "--", sub: "Priority review", icon: "alert-octagon", accent: "text-danger" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "AWS LocalStack", value: "--", sub: "Synthetic metrics", icon: "cloud", accent: "text-info" })}</div>
            <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Illustrative Savings", value: "--", sub: "Not verified billing", icon: "dollar-sign", accent: "text-success" })}</div>
        </div>

        <div class="cm-card mb-4">
            <div class="d-flex justify-content-between align-items-center flex-wrap gap-3">
                <div class="d-flex gap-2 flex-wrap" id="optCategoryFilters">
                    <button class="btn-cm-primary" data-cat="all" type="button">All Categories</button>
                    <button class="btn-cm-secondary" data-cat="Unified" type="button">Unified</button>
                    <button class="btn-cm-secondary" data-cat="Historical" type="button">Simulator Historical</button>
                    <button class="btn-cm-secondary" data-cat="AWS" type="button">AWS LocalStack</button>
                </div>
                <select id="optPriorityFilter" class="form-select cm-select" style="width:auto;">
                    <option value="all">All Priorities</option>
                    <option value="Critical">Critical</option>
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Informational">Informational</option>
                </select>
            </div>
        </div>

        <div id="optList" class="d-flex flex-column gap-3">
            <div class="cm-card text-center text-muted-cm py-4">Loading optimization recommendations...</div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let allItems = [];
    let selectedCategory = "all";

    const listEl = document.getElementById("optList");
    const priorityEl = document.getElementById("optPriorityFilter");
    const filterBtns = document.querySelectorAll("#optCategoryFilters button");

    function renderList() {
        const prio = priorityEl?.value || "all";
        const items = allItems.filter((item) => {
            const matchCat = selectedCategory === "all" || item.category === selectedCategory;
            const matchPrio = prio === "all" || item.severity === prio;
            return matchCat && matchPrio;
        });

        if (!listEl) return;
        if (items.length === 0) {
            listEl.innerHTML = `<div class="cm-card text-center text-muted-cm py-4">No optimization recommendations match the current filter.</div>`;
            return;
        }

        listEl.innerHTML = items.map((item) => `
            <div class="cm-card">
                <div class="d-flex justify-content-between align-items-start flex-wrap gap-2 mb-2">
                    <div>
                        <div class="fw-semibold">${item.vmName} <span class="text-muted-cm xsmall">(${item.vmId})</span></div>
                        <div class="text-muted-cm xsmall">${item.category} · ${item.type}</div>
                    </div>
                    <div class="d-flex align-items-center gap-2 flex-wrap">
                        ${item.confidence ? `<span class="cm-badge badge-neutral">Confidence: ${item.confidence}</span>` : ""}
                        ${item.savings > 0 ? `<span class="cm-badge badge-success">$${item.savings.toFixed(2)}/mo (Illustrative)</span>` : ""}
                        ${priorityBadge(item.severity)}
                    </div>
                </div>
                <p class="small mb-2">${item.explanation}</p>
                ${item.action ? `<p class="small text-info mb-2"><strong>Suggested action:</strong> ${item.action}</p>` : ""}
                <details class="mt-2">
                    <summary class="small text-info" style="cursor:pointer;">Supporting Evidence</summary>
                    <div class="p-3 mt-2 rounded-3 small text-muted-cm" style="background: var(--bg-main); border: 1px solid var(--border-color); white-space: pre-wrap;">${item.evidence}</div>
                </details>
            </div>
        `).join("");
    }

    async function loadOptimization() {
        const alertEl = document.getElementById("optAlertContainer");
        const kpiGrid = document.getElementById("optKpiGrid");

        const [simHistRes, awsHistRes, awsOptRes, unifiedRes] = await Promise.allSettled([
            apiGet(API_ENDPOINTS.historicalOptimization),
            apiGet(API_ENDPOINTS.awsHistoricalOptimization),
            apiGet(API_ENDPOINTS.awsOptimization),
            apiGet(API_ENDPOINTS.unifiedOptimization)
        ]);

        if (isDisposed) return;

        const notices = [];
        const normalized = [];
        let awsSavings = 0;

        if (simHistRes.status === "fulfilled") {
            const recs = simHistRes.value?.analysis?.recommendations || [];
            recs.forEach((r) => {
                const ev = r.evidence || {};
                normalized.push({
                    vmId: r.vm_id,
                    vmName: r.vm_name,
                    category: "Historical",
                    type: r.issue || "Historical Optimization",
                    severity: r.severity || "Medium",
                    confidence: r.confidence || "Unknown",
                    savings: 0,
                    explanation: `${r.recommendation || ""} (${r.reason || ""})`,
                    action: r.action || "",
                    evidence: `Avg CPU: ${ev.average_cpu ?? "--"}%, Peak CPU: ${ev.peak_cpu ?? "--"}%, Avg RAM: ${ev.average_ram ?? "--"}%, Peak RAM: ${ev.peak_ram ?? "--"}%, Monitoring: ${ev.monitoring_hours ?? 0}h, Measurements: ${r.measurements_analyzed ?? 0}`
                });
            });
        } else {
            notices.push(`Simulator historical optimization unavailable (${simHistRes.reason?.message}).`);
        }

        if (awsHistRes.status === "fulfilled") {
            const recs = awsHistRes.value?.analysis?.recommendations || [];
            recs.forEach((r) => {
                normalized.push({
                    vmId: r.vm_id,
                    vmName: r.vm_name,
                    category: "AWS",
                    type: r.issue || "AWS Historical",
                    severity: r.severity || "Medium",
                    confidence: r.confidence || "Unknown",
                    savings: 0,
                    explanation: `${r.recommendation || ""} (${r.reason || ""})`,
                    action: r.action || "",
                    evidence: JSON.stringify(r.evidence || {}, null, 2)
                });
            });
        }

        if (awsOptRes.status === "fulfilled") {
            const analysis = awsOptRes.value?.analysis || {};
            awsSavings = Number(analysis.estimated_monthly_savings_usd || 0);
            (analysis.recommendations || []).forEach((r) => {
                normalized.push({
                    vmId: r.vm_id,
                    vmName: r.vm_name,
                    category: "AWS",
                    type: r.decision || "AWS Unified",
                    severity: r.severity || "Informational",
                    confidence: r.confidence || "Insufficient",
                    savings: Number(r.estimated_monthly_savings_usd || 0),
                    explanation: r.recommendation || "",
                    action: "",
                    evidence: (r.warnings || []).join(" ") || JSON.stringify(r.evidence || [], null, 2)
                });
            });
        } else {
            notices.push(`AWS LocalStack optimization unavailable (${awsOptRes.reason?.message}).`);
        }

        let unifiedSavings = null;
        if (unifiedRes.status === "fulfilled" && unifiedRes.value?.analysis) {
            const uAnalysis = unifiedRes.value.analysis;
            unifiedSavings = Number(uAnalysis.estimated_monthly_savings_usd || 0);
            (uAnalysis.recommendations || []).forEach((r) => {
                normalized.push({
                    vmId: r.vm_id,
                    vmName: r.vm_name,
                    category: "Unified",
                    type: r.decision || "Unified",
                    severity: r.severity || "Informational",
                    confidence: r.confidence || "Insufficient",
                    savings: Number(r.estimated_monthly_savings_usd || 0),
                    explanation: r.recommendation || "",
                    action: "",
                    evidence: `Signals: ${(r.signals || []).join(", ")}\n${(r.warnings || []).join("\n")}`
                });
            });
        } else {
            notices.push("Unified optimization (/api/optimization/unified) returned no payload from backend; showing Simulator Historical and available AWS recommendations.");
        }

        allItems = normalized;

        if (alertEl) {
            alertEl.innerHTML = notices.length ? advisoryBanner(notices.join(" "), "warning") : "";
        }

        const criticalHigh = normalized.filter((i) => i.severity === "Critical" || i.severity === "High").length;
        const awsCount = normalized.filter((i) => i.category === "AWS").length;
        const totalSavings = unifiedSavings !== null ? unifiedSavings : awsSavings;

        if (kpiGrid) {
            kpiGrid.innerHTML = `
                <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Total Recommendations", value: normalized.length, sub: "Across available engines", icon: "sparkles" })}</div>
                <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Critical / High", value: criticalHigh, sub: "Priority review", icon: "alert-octagon", accent: "text-danger" })}</div>
                <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "AWS LocalStack", value: awsCount, sub: "Synthetic metrics", icon: "cloud", accent: "text-info" })}</div>
                <div class="col-12 col-sm-6 col-xl-3">${kpiCard({ label: "Illustrative Savings", value: `$${totalSavings.toFixed(2)}/mo`, sub: "Not verified billing", icon: "dollar-sign", accent: "text-success" })}</div>
            `;
        }

        if (window.lucide) window.lucide.createIcons();
        renderList();
    }

    filterBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
            selectedCategory = btn.dataset.cat;
            filterBtns.forEach((b) => {
                b.className = b === btn ? "btn-cm-primary" : "btn-cm-secondary";
            });
            renderList();
        });
    });

    priorityEl?.addEventListener("change", renderList);

    loadOptimization();
    refreshTimer = setInterval(loadOptimization, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
    };
}
