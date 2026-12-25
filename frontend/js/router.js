import { state } from "./state.js";

const ROUTE_META = {
    overview: { title: "Overview", breadcrumb: "Overview" },
    resources: { title: "Cloud Resources", breadcrumb: "Cloud Resources" },
    monitoring: { title: "Resource Monitoring", breadcrumb: "Monitoring" },
    optimization: { title: "Optimization Center", breadcrumb: "Optimization Center" },
    workload: { title: "Workload Intelligence", breadcrumb: "Workload Intelligence" },
    anomalies: { title: "Anomaly Detection", breadcrumb: "Anomaly Detection" },
    rca: { title: "Root Cause Analysis", breadcrumb: "Root Cause Analysis" },
    advisor: { title: "AI Cloud Advisor", breadcrumb: "AI Cloud Advisor" },
    cost: { title: "Cost Intelligence", breadcrumb: "Cost Intelligence" },
    "ai-overview": { title: "Unified AI Overview", breadcrumb: "AI Overview" }
};

let pageRegistry = {};
let activeCleanup = null;

export function registerPages(registry) {
    pageRegistry = registry;
}

export function getRouteFromHash() {
    const raw = window.location.hash.replace(/^#/, "").trim();
    return ROUTE_META[raw] ? raw : "overview";
}

export function navigateTo(route) {
    if (!ROUTE_META[route]) route = "overview";
    if (window.location.hash !== `#${route}`) {
        window.location.hash = `#${route}`;
    } else {
        renderCurrentRoute();
    }
}

export function renderCurrentRoute() {
    const route = getRouteFromHash();
    state.currentRoute = route;

    if (typeof activeCleanup === "function") {
        activeCleanup();
        activeCleanup = null;
    }

    const meta = ROUTE_META[route];
    const titleEl = document.getElementById("topbarTitle");
    const crumbEl = document.getElementById("breadcrumbCurrent");
    if (titleEl) titleEl.textContent = meta.title;
    if (crumbEl) crumbEl.textContent = meta.breadcrumb;

    document.querySelectorAll("#sidebarNav .nav-item").forEach((link) => {
        link.classList.toggle("active", link.dataset.route === route);
    });

    const container = document.getElementById("pageContainer");
    const pageModule = pageRegistry[route];

    if (container && pageModule) {
        container.innerHTML = pageModule.render();
        if (typeof pageModule.init === "function") {
            activeCleanup = pageModule.init() || null;
        }
        if (window.lucide) {
            window.lucide.createIcons();
        }
        window.scrollTo({ top: 0, behavior: "instant" });
    }

    // Close mobile drawer on navigation
    document.getElementById("appShell")?.classList.remove("mobile-sidebar-open");
}

export function initRouter() {
    window.addEventListener("hashchange", renderCurrentRoute);
    renderCurrentRoute();
}
