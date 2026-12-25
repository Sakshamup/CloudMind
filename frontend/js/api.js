// Centralized CloudMind API client (Phase 2: Live Backend Integration)
// Uses relative URLs for same-origin FastAPI StaticFiles serving.

export const API_ENDPOINTS = {
    health: "/health",
    dashboard: "/api/dashboard",
    resources: "/api/resources",
    history: (limit = 1000) => `/api/history?limit=${limit}`,
    optimization: "/api/optimization",
    historicalOptimization: "/api/optimization/historical",
    unifiedOptimization: "/api/optimization/unified",
    costOptimization: "/api/cost-optimization",
    anomalies: "/api/anomalies",
    forecasting: "/api/forecasting",
    workloadIntelligence: (vmId) => `/api/workload-intelligence/${encodeURIComponent(vmId)}`,
    awsResources: "/api/aws/resources",
    awsMonitoring: "/api/aws/monitoring",
    awsHistory: (limit = 1000) => `/api/aws/history?limit=${limit}`,
    awsOptimization: "/api/aws/optimization",
    awsHistoricalOptimization: "/api/aws/historical-optimization",
    aiOverview: "/api/ai/overview",
    aiCostIntelligence: "/api/ai/cost-intelligence",
    aiCostReport: "/api/ai/cost-report",
    aiRootCause: (incidentId = null) =>
        incidentId
            ? `/api/ai/root-cause?incident_id=${encodeURIComponent(incidentId)}`
            : "/api/ai/root-cause",
    aiAdvisor: "/api/ai/advisor"
};

const inFlightRequests = new Map();

async function request(method, url, { body = null, timeoutMs = 15000, dedupeKey = null } = {}) {
    if (dedupeKey && inFlightRequests.has(dedupeKey)) {
        return inFlightRequests.get(dedupeKey);
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    const exec = (async () => {
        try {
            const options = {
                method,
                signal: controller.signal,
                headers: { Accept: "application/json" }
            };

            if (body !== null) {
                options.headers["Content-Type"] = "application/json";
                options.body = JSON.stringify(body);
            }

            const response = await fetch(url, options);
            const text = await response.text();

            let data = null;
            if (text) {
                try {
                    data = JSON.parse(text);
                } catch {
                    throw new Error(`Invalid JSON response from ${url}`);
                }
            }

            if (!response.ok) {
                const detail = data?.detail || data?.error || response.statusText || "Request failed";
                const err = new Error(`HTTP ${response.status}: ${detail}`);
                err.status = response.status;
                err.payload = data;
                throw err;
            }

            return data;
        } catch (error) {
            if (error.name === "AbortError") {
                throw new Error(`Request timed out after ${Math.round(timeoutMs / 1000)}s (${url})`);
            }
            throw error;
        } finally {
            clearTimeout(timer);
            if (dedupeKey) {
                inFlightRequests.delete(dedupeKey);
            }
        }
    })();

    if (dedupeKey) {
        inFlightRequests.set(dedupeKey, exec);
    }

    return exec;
}

export function apiGet(url, options = {}) {
    return request("GET", url, { dedupeKey: `GET:${url}`, ...options });
}

export function apiPost(url, body, options = {}) {
    return request("POST", url, { body, timeoutMs: 45000, ...options });
}
