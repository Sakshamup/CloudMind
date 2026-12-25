import { API_ENDPOINTS, apiGet } from "../api.js";
import { advisoryBanner, priorityBadge, renderSafeMarkdown } from "../components.js";

function extractRcaSection(text, heading) {
    const regex = new RegExp(`(?:^|\\n)#*\\s*\\**${heading}\\**[:\\s]*([\\s\\S]*?)(?=\\n#*\\s*\\**(?:INCIDENT SUMMARY|EVIDENCE|POSSIBLE ROOT CAUSES|CONFIDENCE AND LIMITATIONS|RECOMMENDED INVESTIGATION STEPS)\\**|$)`, "i");
    const match = text.match(regex);
    return match ? match[1].trim() : "";
}

export function render() {
    return `
        ${advisoryBanner(
            `<strong>AI Root Cause Analysis:</strong> Uses Groq on demand (<code>GET /api/ai/root-cause</code>) over detected incidents. AI-generated possible causes are investigative hypotheses, never confirmed facts.`
        )}

        <div class="cm-card mb-4">
            <div class="row g-3 align-items-end">
                <div class="col-12 col-md-7">
                    <label class="form-label small text-muted-cm" for="rcaIncidentSelect">Detected Incident</label>
                    <select id="rcaIncidentSelect" class="form-select cm-select">
                        <option value="">Loading detected incidents...</option>
                    </select>
                </div>
                <div class="col-12 col-md-5 d-flex justify-content-md-end">
                    <button id="runRcaBtn" class="btn-cm-primary" type="button">
                        <i data-lucide="search-check" class="icon-xs"></i> Analyze Incidents
                    </button>
                </div>
            </div>
        </div>

        <div id="rcaFeedback" class="d-none mb-3"></div>

        <!-- Structured Investigation Workspace -->
        <div class="row g-3">
            <div class="col-12 col-lg-4">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <span class="cm-badge badge-info">OBSERVED EVIDENCE</span>
                        <span id="rcaSeveritySlot"></span>
                    </div>
                    <div id="rcaObservedBody" class="small text-muted-cm">
                        Select an incident to inspect observed CPU, RAM, and supporting disk measurements.
                    </div>
                </div>
            </div>

            <div class="col-12 col-lg-8">
                <div class="cm-card h-100">
                    <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                        <div class="d-flex gap-2 flex-wrap">
                            <span class="cm-badge badge-violet">POSSIBLE ROOT CAUSES</span>
                            <span class="cm-badge badge-success">RECOMMENDED INVESTIGATION</span>
                        </div>
                        <span class="text-muted-cm xsmall">Hypotheses Only · Groq AI</span>
                    </div>
                    <div id="rcaAiBody" class="small text-muted-cm">
                        Click <strong>Analyze Incidents</strong> to investigate detected incidents on demand.
                    </div>
                </div>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let isRunning = false;
    let incidents = [];
    let rcaResults = [];

    const selectEl = document.getElementById("rcaIncidentSelect");
    const runBtn = document.getElementById("runRcaBtn");
    const feedback = document.getElementById("rcaFeedback");
    const observedBody = document.getElementById("rcaObservedBody");
    const aiBody = document.getElementById("rcaAiBody");
    const sevSlot = document.getElementById("rcaSeveritySlot");

    function renderSelectedIncident() {
        const incId = selectEl?.value;
        const inc = incidents.find((i) => i.incident_id === incId);

        if (!inc) {
            if (sevSlot) sevSlot.innerHTML = "";
            if (observedBody) observedBody.textContent = "No incident selected or no anomalies met incident criteria.";
            return;
        }

        if (sevSlot) sevSlot.innerHTML = priorityBadge(inc.severity);

        const ms = inc.measurements || [];
        const peakCpu = ms.length ? Math.max(...ms.map((m) => Number(m.cpu_utilization || 0))).toFixed(1) : "--";
        const peakRam = ms.length ? Math.max(...ms.map((m) => Number(m.ram_utilization || 0))).toFixed(1) : "--";

        const matchedAi = rcaResults.find((r) => r.incident_id === incId);
        const histCount = matchedAi?.evidence?.recent_historical_measurements?.length
            ?? matchedAi?.evidence?.historical_measurements?.length;

        if (observedBody) {
            observedBody.innerHTML = `
                <ul class="ps-3 mb-3">
                    <li class="mb-2"><strong>VM:</strong> ${inc.vm_name} (${inc.vm_id})</li>
                    <li class="mb-2"><strong>Type:</strong> ${inc.incident_type} (${inc.measurement_count} snapshots)</li>
                    <li class="mb-2"><strong>Peak CPU:</strong> ${peakCpu}%</li>
                    <li class="mb-2"><strong>Peak RAM:</strong> ${peakRam}%</li>
                    <li><strong>Window:</strong> ${inc.start_time ? new Date(inc.start_time).toLocaleString() : "--"} to ${inc.end_time ? new Date(inc.end_time).toLocaleString() : "--"}</li>
                </ul>
                <div class="p-2 rounded-3 xsmall" style="background: var(--bg-main); border: 1px solid var(--border-color);">
                    Observed facts from Supabase historical metrics${histCount ? ` (${histCount} supporting records evaluated)` : ""}.
                </div>
            `;
        }

        if (matchedAi && aiBody) {
            if (!matchedAi.success) {
                aiBody.innerHTML = `<div class="text-danger">Analysis failed for ${incId}: ${matchedAi.error || "Unknown error"}</div>`;
                return;
            }

            const text = matchedAi.analysis || "";
            const causes = extractRcaSection(text, "POSSIBLE ROOT CAUSES");
            const confidence = extractRcaSection(text, "CONFIDENCE AND LIMITATIONS");
            const steps = extractRcaSection(text, "RECOMMENDED INVESTIGATION STEPS");

            if (causes || confidence || steps) {
                aiBody.innerHTML = `
                    <div class="d-flex flex-column gap-3">
                        ${causes ? `<div><div class="fw-semibold text-primary-light mb-1">Possible Root Causes (Hypotheses)</div><div class="markdown-body">${renderSafeMarkdown(causes)}</div></div>` : ""}
                        ${confidence ? `<div class="p-3 rounded-3" style="background: var(--bg-main); border: 1px solid var(--border-color);"><div class="fw-semibold text-warning mb-1">Confidence & Missing Evidence</div><div class="markdown-body">${renderSafeMarkdown(confidence)}</div></div>` : ""}
                        ${steps ? `<div><div class="fw-semibold text-success mb-1">Recommended Investigation Steps</div><div class="markdown-body">${renderSafeMarkdown(steps)}</div></div>` : ""}
                    </div>
                `;
            } else {
                aiBody.innerHTML = `<div class="markdown-body">${renderSafeMarkdown(text)}</div>`;
            }
        }
    }

    async function loadIncidents() {
        try {
            const res = await apiGet(API_ENDPOINTS.anomalies);
            if (isDisposed) return;

            incidents = res?.analysis?.incidents || [];
            if (selectEl) {
                if (incidents.length === 0) {
                    selectEl.innerHTML = `<option value="">No incidents detected</option>`;
                } else {
                    selectEl.innerHTML = incidents.map((inc) =>
                        `<option value="${inc.incident_id}">${inc.incident_id} · ${inc.vm_name} (${inc.severity} · ${inc.incident_type})</option>`
                    ).join("");
                }
            }
            renderSelectedIncident();
        } catch (err) {
            if (selectEl) selectEl.innerHTML = `<option value="">Failed to load incidents</option>`;
            if (feedback) {
                feedback.className = "notice-banner notice-banner-warning mb-3";
                feedback.textContent = `Unable to load incidents: ${err.message}`;
            }
        }
    }

    selectEl?.addEventListener("change", renderSelectedIncident);

    runBtn?.addEventListener("click", async () => {
        if (isRunning || !runBtn || !aiBody || !feedback) return;
        const selectedId = selectEl?.value || "";
        if (!selectedId) {
            feedback.className = "notice-banner notice-banner-warning mb-3";
            feedback.textContent = "Please select an incident before running Root Cause Analysis.";
            return;
        }

        isRunning = true;
        runBtn.disabled = true;
        feedback.className = "notice-banner mb-3";
        feedback.innerHTML = `<span class="spinner-border spinner-border-sm text-info me-2"></span>Running AI Root Cause Analysis for ${selectedId} via Groq...`;
        aiBody.textContent = "Investigating selected incident evidence...";

        try {
            const url = API_ENDPOINTS.aiRootCause(selectedId);
            const res = await apiGet(url, { timeoutMs: 120000 });
            if (isDisposed) return;

            rcaResults = res?.analysis?.results || [];
            feedback.className = "notice-banner mb-3";
            feedback.textContent = `Analyzed incident ${selectedId} (${res?.analysis?.successfully_analyzed ?? 0} of ${res?.analysis?.total_incidents ?? 0}) using ${res?.ai_provider || "Groq"}.`;

            if (rcaResults.length === 0) {
                aiBody.textContent = "No analysis was returned for the selected incident.";
            } else {
                renderSelectedIncident();
            }
        } catch (err) {
            if (isDisposed) return;
            const isTimeout = err.message?.includes("timed out");
            const msg = isTimeout
                ? `AI Root Cause Analysis timed out after 120 seconds. Please try again later.`
                : `AI Root Cause Analysis unavailable: ${err.message}`;
            feedback.className = "notice-banner notice-banner-warning mb-3";
            feedback.textContent = msg;
            aiBody.innerHTML = `<span class="text-danger">${msg}</span>`;
        } finally {
            isRunning = false;
            runBtn.disabled = false;
        }
    });

    loadIncidents();

    return () => {
        isDisposed = true;
    };
}
