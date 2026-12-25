import { API_ENDPOINTS, apiPost } from "../api.js";
import { state } from "../state.js";
import { advisoryBanner, renderSafeMarkdown } from "../components.js";

const SUGGESTED_QUESTIONS = [
    "Which VMs are underutilized?",
    "What are the most important infrastructure risks?",
    "Which resources need investigation?",
    "Explain the current optimization recommendations.",
    "What workload patterns have been detected?",
    "How can I reduce estimated infrastructure costs?"
];

export function render() {
    return `
        ${advisoryBanner(
            `<strong>AI Cloud Advisor:</strong> Grounded in CloudMind's Unified Optimization Engine via <code>POST /api/ai/advisor</code>. No API keys are exposed in the frontend, and requests are only sent when you submit a message.`
        )}

        <div class="cm-card p-0 overflow-hidden chat-shell">
            <div class="d-flex justify-content-between align-items-center px-3 py-2 border-bottom" style="border-color: var(--border-color) !important;">
                <div class="d-flex align-items-center gap-2">
                    <i data-lucide="bot" class="icon-sm text-info"></i>
                    <span class="fw-semibold small">CloudMind Advisor</span>
                    <span class="cm-badge badge-violet">Groq · Context-Grounded</span>
                </div>
                <button id="clearChatBtn" type="button" class="btn-cm-secondary btn-sm py-1 px-2">
                    <i data-lucide="trash-2" class="icon-xs"></i> Clear
                </button>
            </div>

            <div id="chatMessages" class="chat-messages"></div>

            <form id="chatForm" class="chat-input-bar">
                <input
                    id="chatInput"
                    type="text"
                    class="form-control cm-input"
                    placeholder="Ask a question about your cloud resources..."
                    autocomplete="off"
                >
                <button id="chatSendBtn" type="submit" class="btn-cm-primary">
                    <i data-lucide="send" class="icon-xs"></i> Send
                </button>
            </form>
        </div>
    `;
}

export function init() {
    let isDisposed = false;
    let isSending = false;

    const messagesEl = document.getElementById("chatMessages");
    const form = document.getElementById("chatForm");
    const input = document.getElementById("chatInput");
    const sendBtn = document.getElementById("chatSendBtn");
    const clearBtn = document.getElementById("clearChatBtn");

    function renderMessages() {
        if (!messagesEl) return;

        if (state.advisorMessages.length === 0) {
            messagesEl.innerHTML = `
                <div class="my-auto text-center px-3">
                    <div class="brand-logo mx-auto mb-3" style="width:48px;height:48px;">
                        <i data-lucide="sparkles" class="icon-md"></i>
                    </div>
                    <h2 class="h5 fw-bold mb-2">Ask CloudMind About Your Infrastructure</h2>
                    <p class="text-muted-cm small mx-auto mb-4" style="max-width:520px;">
                        Ask questions about resource utilization, anomalies, workload clusters, or illustrative cost savings.
                    </p>
                    <div class="d-flex flex-wrap justify-content-center gap-2">
                        ${SUGGESTED_QUESTIONS.map((q) => `<button type="button" class="chip-btn" data-suggest="${q}" ${isSending ? "disabled" : ""}>${q}</button>`).join("")}
                    </div>
                </div>
            `;
            messagesEl.querySelectorAll("[data-suggest]").forEach((chip) => {
                chip.addEventListener("click", () => sendPrompt(chip.dataset.suggest));
            });
            if (window.lucide) window.lucide.createIcons();
            return;
        }

        messagesEl.innerHTML = state.advisorMessages.map((msg, idx) => {
            if (msg.role === "user") {
                return `<div class="chat-bubble chat-bubble-user">${renderSafeMarkdown(msg.text)}</div>`;
            }
            if (msg.role === "loading") {
                return `
                    <div class="chat-bubble chat-bubble-ai d-flex align-items-center gap-2 text-muted-cm small">
                        <span class="spinner-border spinner-border-sm text-info" role="status" aria-hidden="true"></span>
                        <span>Analyzing live CloudMind context via Groq...</span>
                    </div>
                `;
            }
            if (msg.role === "error") {
                return `<div class="chat-bubble chat-bubble-ai text-danger small">${msg.text}</div>`;
            }
            const metaLine = msg.contextResources !== undefined
                ? ` · ${msg.contextResources} resources in context`
                : "";
            return `
                <div class="chat-bubble chat-bubble-ai">
                    <div class="d-flex justify-content-between align-items-center mb-2 gap-2 flex-wrap">
                        <span class="xsmall fw-semibold text-info">CloudMind Advisor (${msg.provider || "Groq"}${metaLine})</span>
                        <button type="button" class="btn-cm-secondary py-0 px-2 xsmall" data-copy-idx="${idx}">
                            <i data-lucide="copy" class="icon-xs"></i> Copy
                        </button>
                    </div>
                    <div class="markdown-body small">${renderSafeMarkdown(msg.text)}</div>
                </div>
            `;
        }).join("");

        messagesEl.querySelectorAll("[data-copy-idx]").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const msg = state.advisorMessages[Number(btn.dataset.copyIdx)];
                if (msg && navigator.clipboard) {
                    await navigator.clipboard.writeText(msg.text);
                    btn.textContent = "Copied";
                }
            });
        });

        messagesEl.scrollTop = messagesEl.scrollHeight;
        if (window.lucide) window.lucide.createIcons();
    }

    async function sendPrompt(text) {
        const clean = text.trim();
        if (!clean || isSending) return;

        isSending = true;
        if (sendBtn) sendBtn.disabled = true;
        if (input) {
            input.value = "";
            input.disabled = true;
        }

        state.advisorMessages.push({ role: "user", text: clean });
        state.advisorMessages.push({ role: "loading", text: "" });
        renderMessages();

        try {
            const res = await apiPost(API_ENDPOINTS.aiAdvisor, { question: clean });
            if (isDisposed) return;

            state.advisorMessages.pop();
            const answer = res?.response?.answer;
            if (!res?.response?.success || !answer) {
                state.advisorMessages.push({
                    role: "error",
                    text: res?.response?.error || "AI Cloud Advisor returned an empty response."
                });
            } else {
                state.advisorMessages.push({
                    role: "ai",
                    text: answer,
                    provider: res.response.ai_provider || "Groq",
                    contextResources: res.context_resources
                });
            }
        } catch (err) {
            if (isDisposed) return;
            state.advisorMessages.pop();
            state.advisorMessages.push({
                role: "error",
                text: `AI Cloud Advisor is unavailable: ${err.message}`
            });
        } finally {
            isSending = false;
            if (sendBtn) sendBtn.disabled = false;
            if (input) input.disabled = false;
            renderMessages();
        }
    }

    form?.addEventListener("submit", (e) => {
        e.preventDefault();
        sendPrompt(input?.value || "");
    });

    clearBtn?.addEventListener("click", () => {
        if (isSending) return;
        state.advisorMessages = [];
        renderMessages();
    });

    renderMessages();

    return () => {
        isDisposed = true;
    };
}
