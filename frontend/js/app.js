import { API_ENDPOINTS, apiGet } from "./api.js";
import { state } from "./state.js";
import { initRouter, navigateTo, registerPages } from "./router.js";

import * as overviewPage from "./pages/overview.js";
import * as resourcesPage from "./pages/resources.js";
import * as monitoringPage from "./pages/monitoring.js";
import * as optimizationPage from "./pages/optimization.js";
import * as workloadPage from "./pages/workload.js";
import * as anomaliesPage from "./pages/anomalies.js";
import * as rcaPage from "./pages/rca.js";
import * as advisorPage from "./pages/advisor.js";
import * as costPage from "./pages/cost.js";
import * as aiOverviewPage from "./pages/aiOverview.js";

registerPages({
    overview: overviewPage,
    resources: resourcesPage,
    monitoring: monitoringPage,
    optimization: optimizationPage,
    workload: workloadPage,
    anomalies: anomaliesPage,
    rca: rcaPage,
    advisor: advisorPage,
    cost: costPage,
    "ai-overview": aiOverviewPage
});

const PAGE_SEARCH_ITEMS = [
    { label: "Overview", route: "overview", type: "Page" },
    { label: "Cloud Resources", route: "resources", type: "Page" },
    { label: "Monitoring", route: "monitoring", type: "Page" },
    { label: "Optimization Center", route: "optimization", type: "Page" },
    { label: "Workload Intelligence", route: "workload", type: "Page" },
    { label: "Anomaly Detection", route: "anomalies", type: "Page" },
    { label: "Root Cause Analysis", route: "rca", type: "Page" },
    { label: "AI Cloud Advisor", route: "advisor", type: "Page" },
    { label: "Cost Intelligence", route: "cost", type: "Page" },
    { label: "AI Overview", route: "ai-overview", type: "Page" }
];

async function updateBackendStatus() {
    const badge = document.getElementById("backendStatusBadge");
    if (!badge) return;

    try {
        const res = await apiGet(API_ENDPOINTS.health, { timeoutMs: 5000 });
        const healthy = res && res.status === "healthy";
        state.backendConnected = healthy;
        badge.innerHTML = healthy
            ? `<span class="status-dot status-dot-green"></span><span class="d-none d-sm-inline">Backend Connected</span>`
            : `<span class="status-dot status-dot-amber"></span><span class="d-none d-sm-inline">Backend Degraded</span>`;
    } catch {
        state.backendConnected = false;
        badge.innerHTML = `<span class="status-dot status-dot-red"></span><span class="d-none d-sm-inline">Backend Unreachable</span>`;
    }
}

function initShellControls() {
    const shell = document.getElementById("appShell");
    const collapseBtn = document.getElementById("sidebarCollapseBtn");
    const mobileMenuBtn = document.getElementById("mobileMenuBtn");
    const mobileCloseBtn = document.getElementById("mobileCloseBtn");
    const backdrop = document.getElementById("sidebarBackdrop");

    collapseBtn?.addEventListener("click", () => {
        state.sidebarCollapsed = !state.sidebarCollapsed;
        shell?.classList.toggle("sidebar-collapsed", state.sidebarCollapsed);
    });

    mobileMenuBtn?.addEventListener("click", () => {
        shell?.classList.add("mobile-sidebar-open");
    });

    const closeMobile = () => shell?.classList.remove("mobile-sidebar-open");
    mobileCloseBtn?.addEventListener("click", closeMobile);
    backdrop?.addEventListener("click", closeMobile);

    // Global Search (pages + discovered live resources)
    const searchInput = document.getElementById("globalSearchInput");
    const searchDropdown = document.getElementById("globalSearchResults");

    searchInput?.addEventListener("input", () => {
        const q = searchInput.value.trim().toLowerCase();
        if (!q || !searchDropdown) {
            searchDropdown?.classList.add("d-none");
            return;
        }
        const resourceItems = state.knownResources.map((vm) => ({
            label: `${vm.name} (${vm.id})`,
            route: "resources",
            type: "Resource"
        }));
        const allItems = [...PAGE_SEARCH_ITEMS, ...resourceItems];
        const matches = allItems.filter((item) => item.label.toLowerCase().includes(q)).slice(0, 8);

        if (matches.length === 0) {
            searchDropdown.innerHTML = `<div class="p-2 small text-muted-cm">No matches found</div>`;
        } else {
            searchDropdown.innerHTML = matches.map((m) => `
                <a href="#${m.route}" class="search-result-item" data-search-route="${m.route}">
                    <span>${m.label}</span>
                    <span class="cm-badge badge-neutral">${m.type}</span>
                </a>
            `).join("");
        }
        searchDropdown.classList.remove("d-none");
    });

    document.addEventListener("click", (e) => {
        if (!e.target.closest(".global-search-wrap")) {
            searchDropdown?.classList.add("d-none");
        }
        const hit = e.target.closest("[data-search-route]");
        if (hit) {
            searchDropdown?.classList.add("d-none");
            if (searchInput) searchInput.value = "";
            navigateTo(hit.dataset.searchRoute);
        }
    });
}

document.addEventListener("DOMContentLoaded", () => {
    initShellControls();
    initRouter();
    updateBackendStatus();
    setInterval(updateBackendStatus, 60000);
    if (window.lucide) {
        window.lucide.createIcons();
    }
});
