import { API_ENDPOINTS, apiGet } from "../api.js";
import { state } from "../state.js";
import {
    advisoryBanner,
    openDetailModal,
    progressCell,
    statusBadge
} from "../components.js";

let refreshTimer = null;

export function render() {
    return `
        <div id="resAlertContainer"></div>

        <div class="cm-card mb-4">
            <div class="row g-3 align-items-end">
                <div class="col-12 col-md-4">
                    <label class="form-label small text-muted-cm" for="resSearchInput">Search Resource</label>
                    <input id="resSearchInput" type="search" class="form-control cm-input" placeholder="Filter by name or ID...">
                </div>
                <div class="col-6 col-md-4">
                    <label class="form-label small text-muted-cm" for="resProviderFilter">Provider / Source</label>
                    <select id="resProviderFilter" class="form-select cm-select">
                        <option value="all">All Providers</option>
                        <option value="simulator">CloudMind Simulator</option>
                        <option value="aws_localstack">AWS LocalStack (Synthetic)</option>
                    </select>
                </div>
                <div class="col-6 col-md-4">
                    <label class="form-label small text-muted-cm" for="resStatusFilter">Status</label>
                    <select id="resStatusFilter" class="form-select cm-select">
                        <option value="all">All Statuses</option>
                        <option value="Healthy">Healthy</option>
                        <option value="High Usage">High Usage</option>
                        <option value="Underutilized">Underutilized</option>
                        <option value="running">running (EC2)</option>
                    </select>
                </div>
            </div>
        </div>

        <div class="cm-card">
            <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                <h2 class="section-title">Resource Inventory</h2>
                <span class="text-muted-cm small" id="resCountLabel">Loading resources...</span>
            </div>

            <div class="table-responsive">
                <table class="table cm-table align-middle">
                    <thead>
                        <tr>
                            <th>Resource</th>
                            <th>Provider</th>
                            <th>Specs</th>
                            <th>CPU</th>
                            <th>RAM</th>
                            <th>Disk</th>
                            <th>Status</th>
                            <th class="text-end">Action</th>
                        </tr>
                    </thead>
                    <tbody id="resTableBody">
                        <tr><td colspan="8" class="text-center py-4 text-muted-cm">Loading resources from backend...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let combinedResources = [];

    const searchEl = document.getElementById("resSearchInput");
    const providerEl = document.getElementById("resProviderFilter");
    const statusEl = document.getElementById("resStatusFilter");
    const tbody = document.getElementById("resTableBody");
    const countLabel = document.getElementById("resCountLabel");
    const alertEl = document.getElementById("resAlertContainer");

    function renderRows() {
        const q = (searchEl?.value || "").trim().toLowerCase();
        const provider = providerEl?.value || "all";
        const status = statusEl?.value || "all";

        const filtered = combinedResources.filter((vm) => {
            const matchQ = !q || (vm.name || "").toLowerCase().includes(q) || (vm.id || "").toLowerCase().includes(q);
            const matchP = provider === "all" || vm._sourceKey === provider;
            const matchS = status === "all" || vm.status === status;
            return matchQ && matchP && matchS;
        });

        if (countLabel) {
            countLabel.textContent = `Showing ${filtered.length} of ${combinedResources.length} resources`;
        }

        if (!tbody) return;
        if (filtered.length === 0) {
            tbody.innerHTML = `<tr><td colspan="8" class="text-center py-4 text-muted-cm">No resources match the selected filters.</td></tr>`;
            return;
        }

        tbody.innerHTML = filtered.map((vm) => {
            const isAws = vm._sourceKey === "aws_localstack";
            const providerBadge = isAws
                ? `<span class="cm-badge badge-violet">AWS LocalStack (Synthetic)</span>`
                : `<span class="cm-badge badge-info">CloudMind Simulator</span>`;
            const specs = vm.cpu_cores && vm.memory_gb
                ? `${vm.cpu_cores} vCPU · ${vm.memory_gb} GB`
                : (vm.instance_type || "--");

            return `
                <tr>
                    <td>
                        <div class="fw-semibold">${vm.name}</div>
                        <div class="text-muted-cm xsmall">${vm.id}</div>
                    </td>
                    <td>${providerBadge}</td>
                    <td class="text-muted-cm small">${specs}</td>
                    <td style="min-width:130px;">${progressCell(vm.cpu_utilization)}</td>
                    <td style="min-width:130px;">${progressCell(vm.ram_utilization)}</td>
                    <td style="min-width:130px;">${progressCell(vm.disk_utilization)}</td>
                    <td>${statusBadge(vm.status)}</td>
                    <td class="text-end">
                        <button class="btn-cm-secondary btn-sm py-1 px-2" data-inspect-id="${vm.id}" type="button">Inspect</button>
                    </td>
                </tr>
            `;
        }).join("");

        tbody.querySelectorAll("[data-inspect-id]").forEach((btn) => {
            btn.addEventListener("click", () => {
                const vm = combinedResources.find((item) => item.id === btn.dataset.inspectId);
                if (!vm) return;
                const isAws = vm._sourceKey === "aws_localstack";
                openDetailModal(
                    `${vm.name} (${vm.id})`,
                    `
                        <div class="row g-3 mb-3">
                            <div class="col-6 col-md-3">
                                <div class="text-muted-cm xsmall">Source</div>
                                <div class="fw-semibold small">${isAws ? "AWS LocalStack (Synthetic)" : "CloudMind Simulator"}</div>
                            </div>
                            <div class="col-6 col-md-3">
                                <div class="text-muted-cm xsmall">Specs</div>
                                <div class="fw-semibold small">${vm.cpu_cores ?? "--"} vCPU · ${vm.memory_gb ?? "--"} GB</div>
                            </div>
                            <div class="col-6 col-md-3">
                                <div class="text-muted-cm xsmall">Status</div>
                                <div>${statusBadge(vm.status)}</div>
                            </div>
                            <div class="col-6 col-md-3">
                                <div class="text-muted-cm xsmall">${isAws ? "Instance Type / AZ" : "Workload Profile"}</div>
                                <div class="fw-semibold small">${isAws ? `${vm.instance_type || "--"} (${vm.availability_zone || "--"})` : (vm.workload_profile || "--")}</div>
                            </div>
                        </div>
                        <div class="p-3 rounded-3" style="background: var(--bg-main); border: 1px solid var(--border-color);">
                            <div class="small mb-2"><strong>CPU:</strong> ${vm.cpu_utilization !== null && vm.cpu_utilization !== undefined ? vm.cpu_utilization + "%" : "N/A"}</div>
                            <div class="small mb-2"><strong>RAM:</strong> ${vm.ram_utilization !== null && vm.ram_utilization !== undefined ? vm.ram_utilization + "%" : "N/A"}</div>
                            <div class="small mb-2"><strong>Disk:</strong> ${vm.disk_utilization !== null && vm.disk_utilization !== undefined ? vm.disk_utilization + "%" : "N/A"}</div>
                            <div class="small mb-0"><strong>Network:</strong> ${vm.network_mbps !== null && vm.network_mbps !== undefined ? vm.network_mbps + " Mbps" : "Not supplied by source"}</div>
                        </div>
                    `
                );
            });
        });
    }

    async function loadResources() {
        const [simRes, awsRes] = await Promise.allSettled([
            apiGet(API_ENDPOINTS.resources),
            apiGet(API_ENDPOINTS.awsResources)
        ]);

        if (isDisposed) return;

        const notices = [];
        const list = [];

        if (simRes.status === "fulfilled") {
            const simItems = (simRes.value?.resources || []).map((r) => ({ ...r, _sourceKey: "simulator" }));
            list.push(...simItems);
        } else {
            notices.push(`Simulator resources unavailable: ${simRes.reason?.message}`);
        }

        if (awsRes.status === "fulfilled") {
            const awsItems = (awsRes.value?.resources || []).map((r) => ({ ...r, _sourceKey: "aws_localstack" }));
            list.push(...awsItems);
            notices.push(`AWS LocalStack: ${awsRes.value?.metric_type || "Synthetic LocalStack metrics"}.`);
        } else {
            notices.push(`AWS LocalStack unavailable (${awsRes.reason?.message || "503"}). Simulator resources remain active.`);
        }

        combinedResources = list;
        state.knownResources = list;

        if (alertEl) {
            alertEl.innerHTML = advisoryBanner(notices.join(" "), awsRes.status === "rejected" ? "warning" : "info");
            if (window.lucide) window.lucide.createIcons();
        }

        renderRows();
    }

    searchEl?.addEventListener("input", renderRows);
    providerEl?.addEventListener("change", renderRows);
    statusEl?.addEventListener("change", renderRows);

    loadResources();
    refreshTimer = setInterval(loadResources, 60000);

    return () => {
        isDisposed = true;
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = null;
    };
}
