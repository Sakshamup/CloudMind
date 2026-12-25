// Reusable UI component builders for CloudMind

export function demoBadge(label = "Demo Placeholder") {
    return `<span class="demo-pill"><i data-lucide="flask-conical" class="icon-xs"></i> ${label}</span>`;
}

export function advisoryBanner(text, variant = "info") {
    const cls = variant === "warning" ? "notice-banner notice-banner-warning" : "notice-banner";
    const icon = variant === "warning" ? "alert-circle" : "info";
    return `
        <div class="${cls} mb-4">
            <i data-lucide="${icon}" class="icon-sm flex-shrink-0 mt-1"></i>
            <div>${text}</div>
        </div>
    `;
}

export function kpiCard({ label, value, sub, icon, accent = "text-primary-light", badge = "" }) {
    return `
        <div class="kpi-card">
            <div class="kpi-label">
                <span>${label}</span>
                <i data-lucide="${icon}" class="icon-sm text-muted-cm"></i>
            </div>
            <div class="kpi-value ${accent}">${value}</div>
            <div class="d-flex align-items-center justify-content-between gap-2 flex-wrap">
                <span class="kpi-sub">${sub}</span>
                ${badge}
            </div>
        </div>
    `;
}

export function statusBadge(status) {
    const map = {
        Healthy: "badge-success",
        "High Usage": "badge-danger",
        Underutilized: "badge-warning",
        running: "badge-info"
    };
    const cls = map[status] || "badge-neutral";
    return `<span class="cm-badge ${cls}">${status}</span>`;
}

export function priorityBadge(level) {
    const map = {
        Critical: "badge-danger",
        High: "badge-warning",
        Medium: "badge-info",
        Low: "badge-success",
        Informational: "badge-neutral"
    };
    return `<span class="cm-badge ${map[level] || "badge-neutral"}">${level}</span>`;
}

export function progressCell(value) {
    if (value === null || value === undefined) {
        return `<span class="text-muted-cm">N/A</span>`;
    }
    const color = value >= 85 ? "#EF4444" : value >= 70 ? "#F59E0B" : "#22C55E";
    return `
        <div class="d-flex align-items-center gap-2">
            <div class="cm-progress flex-grow-1">
                <div class="cm-progress-bar" style="width:${value}%; background:${color};"></div>
            </div>
            <span class="small fw-medium" style="min-width:40px; text-align:right;">${value}%</span>
        </div>
    `;
}

export function openDetailModal(title, bodyHtml) {
    const titleEl = document.getElementById("detailModalTitle");
    const bodyEl = document.getElementById("detailModalBody");
    if (titleEl) titleEl.textContent = title;
    if (bodyEl) bodyEl.innerHTML = bodyHtml;
    const modalEl = document.getElementById("detailModal");
    if (modalEl && window.bootstrap) {
        bootstrap.Modal.getOrCreateInstance(modalEl).show();
        if (window.lucide) window.lucide.createIcons();
    }
}

export function renderSafeMarkdown(markdownText) {
    if (!window.marked || !window.DOMPurify) {
        return `<pre class="mb-0" style="white-space:pre-wrap;">${markdownText}</pre>`;
    }
    const rawHtml = window.marked.parse(markdownText || "");
    return window.DOMPurify.sanitize(rawHtml);
}

export function createDarkChart(canvasId, config) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return null;

    const defaults = {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { intersect: false, mode: "index" },
        plugins: {
            legend: { labels: { color: "#94A3B8", boxWidth: 12 } }
        },
        scales: {
            x: {
                ticks: { color: "#94A3B8", maxTicksLimit: 7 },
                grid: { display: false }
            },
            y: {
                beginAtZero: true,
                ticks: { color: "#94A3B8" },
                grid: { color: "rgba(37, 51, 75, 0.7)" }
            }
        }
    };

    const mergedOptions = {
        ...defaults,
        ...(config.options || {}),
        plugins: { ...defaults.plugins, ...(config.options?.plugins || {}) },
        scales: config.options?.scales === false ? undefined : { ...defaults.scales, ...(config.options?.scales || {}) }
    };

    return new Chart(canvas, { ...config, options: mergedOptions });
}
