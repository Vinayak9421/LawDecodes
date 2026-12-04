/**
 * Clause_generation.js
 * ────────────────────
 * Mode A (redirect): URL contains ?session_id=<id>
 *   → Fetches defective clauses from MongoDB, shows imported context banner,
 *     sends them as context with every query to POST /legal-clause-chat
 *
 * Mode B (direct): No URL params
 *   → Standard chat UI, plain queries to POST /legal-clause-chat
 *
 * All sessions persisted to clause_generation_sessions collection via
 *   POST /api/clause-gen-sessions (messages array)
 */
document.addEventListener("DOMContentLoaded", async () => {
  const token       = localStorage.getItem("access_token");
  const API_BASE_URL = "http://127.0.0.1:8000";

  // Detect mode from URL
  const urlParams        = new URLSearchParams(window.location.search);
  const sourceSessionId  = urlParams.get("session_id");   // null in Mode B
  let   contextClauses   = [];   // populated in Mode A
  let   sessions         = [];
  let   currentId        = null;
  let   saveTimeout;

  const EMPTY_CHAT_HTML = `
    <div id="emptyChat" class="empty-chat-container">
        <div class="empty-chat-logo">LawDecodes</div>
        <h2>Clause Advisor</h2>
        <p>Ask about any legal clause — what it means, how it should be structured, or what Indian law says about it.</p>
    </div>`;

  // --- DOM REFS ---
  const dom = {
    chatWindow:      document.getElementById("chatWindow"),
    chatNameEl:      document.getElementById("chatName"),
    chatList:        document.getElementById("chatList"),
    newChatBtn:      document.getElementById("newChatBtn"),
    chatForm:        document.getElementById("chatInputForm"),
    chatInput:       document.getElementById("chatInput"),
    exitBtn:         document.getElementById("exitBtn"),
    saveStatusEl:    document.getElementById("saveStatus"),
    themeToggleBtn:  document.getElementById("theme-toggle-btn"),
    usernameDisplay: document.getElementById("username-display"),
  };

  // --- AUTH WRAPPER ---
  async function authorizedFetch(url, options = {}) {
    const defaultOptions = {
      headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", ...options.headers },
      keepalive: true,
    };
    if (options.body instanceof FormData) delete defaultOptions.headers["Content-Type"];
    const response = await fetch(url, { ...options, ...defaultOptions });
    if (response.status === 401) {
      localStorage.removeItem("access_token");
      alert("Your session has expired. Please log in again.");
      window.location.href = "./Login.html";
      throw new Error("Session expired");
    }
    return response;
  }

  // --- MESSAGE HELPERS ---
  function createMessageHTML(content, time, isUser = false, isTyping = false) {
    const userAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/><path d="M12 15C14.2091 15 16 13.2091 16 11C16 8.79086 14.2091 7 12 7C9.79086 7 8 8.79086 8 11C8 13.2091 9.79086 15 12 15Z" stroke="currentColor" stroke-width="1.5"/><path d="M19.0002 19.5C19.0002 16.4624 15.8662 14 12.0002 14C8.13418 14 5.00024 16.4624 5.00024 19.5" stroke="currentColor" stroke-width="1.5"/></svg>`;
    const assistantAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 8V4m0 0a1.5 1.5 0 100 3 1.5 1.5 0 000-3z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 14a2.5 2.5 0 100 5 2.5 2.5 0 000-5z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M17 12a5 5 0 10-10 0 5 5 0 0010 0z" stroke="currentColor" stroke-width="1.5"/></svg>`;
    const wrapperClass = isUser ? "message-wrapper user" : "message-wrapper assistant";
    const messageClass = isTyping ? "message typing-message" : "message";
    return `<div class="${wrapperClass}"><div class="message-avatar">${isUser ? userAvatar : assistantAvatar}</div><div class="message-body"><div class="${messageClass}">${content}</div><div class="message-time">${time}</div></div></div>`;
  }

  function addAssistantMessage(text, sources, timeTaken) {
    const time    = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    let fullText  = text || "";
    if (Array.isArray(sources) && sources.length > 0) {
      fullText += `\n\n**Sources:**\n${sources.filter(s => s).map(s => `- ${s}`).join("\n")}`;
    }
    const rendered  = marked.parse(fullText);
    const timeBadge = timeTaken ? `<span class="time-badge">⏱ ${timeTaken}</span>` : "";
    const content   = `<div class="message-content"><div>${rendered}</div>${timeBadge}<button type="button" class="copy-btn">Copy</button></div>`;
    const tempDiv   = document.createElement("div");
    tempDiv.innerHTML = createMessageHTML(content, time, false);
    dom.chatWindow.appendChild(tempDiv.firstElementChild);
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    hljs.highlightAll();
  }

  function showTypingIndicator() {
    const time    = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    const content = `<div class="typing-indicator"><span></span><span></span><span></span></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", createMessageHTML(content, time, false, true));
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }

  function removeTypingIndicator() {
    const el = dom.chatWindow.querySelector(".typing-indicator");
    if (el) el.closest(".message-wrapper").remove();
  }

  // ── Mode A: build imported context banner ──────────────────────────────────
  function buildImportedBanner(defectiveClauses, filename) {
    const STATUS_PILL = { violation: "pill-violation", warning: "pill-warning", advisory: "pill-advisory" };
    const pills = defectiveClauses.map(c => {
      const cls   = STATUS_PILL[c.status] || "pill-advisory";
      const label = c.clause_type || "Unknown";
      return `<span class="defective-clause-pill ${cls}">${label} (${c.status})</span>`;
    }).join("");
    return `
      <div class="imported-context-banner">
        <div><strong>📋 Imported from Document Check</strong> — ${filename || "Your Document"}</div>
        <div>The following clauses were flagged as defective:</div>
        <div style="display:flex;flex-wrap:wrap;gap:4px;">${pills}</div>
        <small style="opacity:0.65;">Your questions below will be answered in the context of these issues.</small>
      </div>`;
  }

  // ── Build in-memory messages array for persistence ─────────────────────────
  function collectMessages() {
    const msgs = [];
    dom.chatWindow.querySelectorAll(".message-wrapper").forEach(wrapper => {
      const role    = wrapper.classList.contains("user") ? "user" : "assistant";
      const preEl   = wrapper.querySelector(".message-content pre");
      const divEl   = wrapper.querySelector(".message-content > div");
      const content = preEl ? preEl.textContent : (divEl ? divEl.textContent : "");
      if (content.trim()) msgs.push({ role, content: content.trim(), timestamp: new Date().toISOString() });
    });
    return msgs;
  }

  // ── SAVE to backend ────────────────────────────────────────────────────────
  async function saveSession() {
    if (!token || !currentId) return;
    const session = sessions.find(s => s.id === currentId);
    if (!session || !dom.chatWindow.querySelector(".message-wrapper")) return;

    // Title from first user message
    if (session.isNew) {
      const firstUser = dom.chatWindow.querySelector(".message-wrapper.user .message-content pre");
      if (firstUser) {
        const t = firstUser.textContent.trim();
        session.name = t.length > 40 ? t.substring(0, 40) + "..." : t;
        dom.chatNameEl.textContent = session.name;
      }
    }

    clearTimeout(saveTimeout);
    dom.saveStatusEl.textContent = "Saving...";
    dom.saveStatusEl.style.opacity = "1";

    try {
      await authorizedFetch(`${API_BASE_URL}/api/clause-gen-sessions`, {
        method: "POST",
        body: JSON.stringify({
          chat_id:                    String(session.id),
          title:                      session.name,
          messages:                   collectMessages(),
          source:                     sourceSessionId ? "document_check_redirect" : "direct_chat",
          source_doc_session_id:      sourceSessionId || null,
          imported_defective_clauses: contextClauses,
        }),
      });
      if (session.isNew) { session.isNew = false; renderChatList(); }
      dom.saveStatusEl.textContent = "Saved";
      saveTimeout = setTimeout(() => { dom.saveStatusEl.style.opacity = "0"; }, 2000);
    } catch (err) {
      if (err.message !== "Session expired") {
        dom.saveStatusEl.textContent = "Error saving";
      }
    }
  }

  // ── RENDER sidebar ─────────────────────────────────────────────────────────
  function renderChatList() {
    dom.chatList.innerHTML = "";
    sessions.forEach(s => {
      const li = document.createElement("li");
      li.dataset.id = String(s.id);
      if (String(s.id) === String(currentId)) li.classList.add("active");
      const badge = s.isRedirect ? `<span class="redirect-badge" title="From Document Check">🔗</span>` : "";
      li.innerHTML = `<span class="chat-title">${s.name}${badge}</span><button class="delete-chat-btn" title="Delete"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg></button>`;
      dom.chatList.appendChild(li);
    });
  }

  function activateChat(chatId) {
    currentId = String(chatId);
    const session = sessions.find(s => String(s.id) === String(chatId));
    if (session) {
      dom.chatNameEl.textContent = session.name;
      dom.chatWindow.innerHTML   = session.html || EMPTY_CHAT_HTML;
      renderChatList();
      dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    }
  }

  // ── COPY button ────────────────────────────────────────────────────────────
  dom.chatWindow.addEventListener("click", (e) => {
    if (e.target.classList.contains("copy-btn")) {
      const div = e.target.closest(".message-content").querySelector("div");
      if (div) navigator.clipboard.writeText(div.textContent).then(() => {
        e.target.textContent = "Copied!";
        setTimeout(() => { e.target.textContent = "Copy"; }, 2000);
      });
    }
  });

  // ── FORM SUBMIT ────────────────────────────────────────────────────────────
  dom.chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = dom.chatInput.value.trim();
    if (!query) return;

    if (document.getElementById("emptyChat")) dom.chatWindow.innerHTML = "";

    const time    = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    const content = `<div class="message-content"><pre>${query}</pre></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", createMessageHTML(content, time, true));
    dom.chatInput.value = "";
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;

    if (!dom.chatWindow.querySelectorAll(".message-wrapper.user").length > 1) {
      await saveSession();
    }

    showTypingIndicator();
    try {
      const res = await authorizedFetch(`${API_BASE_URL}/legal-clause-chat`, {
        method: "POST",
        body:   JSON.stringify({ query, context_clauses: contextClauses }),
      });
      if (!res.ok) throw new Error((await res.json()).detail || "Failed.");
      const result = await res.json();
      removeTypingIndicator();
      addAssistantMessage(result.answer, result.sources, result.time_taken);
    } catch (err) {
      if (err.message !== "Session expired") {
        removeTypingIndicator();
        addAssistantMessage(`Sorry, an error occurred: ${err.message}`);
      }
    }
    await saveSession();
  });

  // ── SIDEBAR events ─────────────────────────────────────────────────────────
  dom.newChatBtn.addEventListener("click", async () => {
    await saveSession();
    contextClauses = [];   // clear context when starting fresh
    const newId = String(Date.now());
    sessions.unshift({ id: newId, name: "New Clause Chat", html: "", isNew: true, isRedirect: false });
    activateChat(newId);
    // Remove imported banner if present
    const banner = dom.chatWindow.querySelector(".imported-context-banner");
    if (banner) banner.remove();
  });

  dom.chatList.addEventListener("click", async (e) => {
    const li = e.target.closest("li");
    if (!li) return;
    const cid = li.dataset.id;
    if (e.target.closest(".delete-chat-btn")) {
      if (!confirm("Delete this chat?")) return;
      try {
        await authorizedFetch(`${API_BASE_URL}/api/clause-gen-sessions/${cid}`, { method: "DELETE" });
        sessions = sessions.filter(s => s.id !== cid);
        if (currentId === cid) {
          sessions.length > 0 ? activateChat(sessions[0].id) : dom.newChatBtn.click();
        } else { renderChatList(); }
      } catch (err) { if (err.message !== "Session expired") alert("Could not delete."); }
    } else if (cid !== currentId) {
      await saveSession();
      activateChat(cid);
    }
  });

  // ── EXIT + THEME ───────────────────────────────────────────────────────────
  dom.exitBtn.addEventListener("click", async (e) => {
    e.preventDefault();
    await saveSession();
    window.location.href = "./MainHomePage.html";
  });
  dom.themeToggleBtn.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-mode");
    localStorage.setItem("theme", isDark ? "dark" : "light");
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") saveSession();
  });
  function applyTheme() { if (localStorage.getItem("theme") === "dark") document.body.classList.add("dark-mode"); }

  // ── INIT ───────────────────────────────────────────────────────────────────
  async function initializePage() {
    if (!token) { window.location.href = "./Login.html"; return; }

    try {
      // Parallel: load profile + existing sessions
      const [profileRes, sessionsRes] = await Promise.all([
        authorizedFetch(`${API_BASE_URL}/api/profile`),
        authorizedFetch(`${API_BASE_URL}/api/clause-gen-sessions`),
      ]);

      if (profileRes.ok) {
        const pd = await profileRes.json();
        dom.usernameDisplay.textContent = pd.name || "User";
      }

      if (sessionsRes.ok) {
        const saved = await sessionsRes.json();
        sessions = saved.map(c => ({
          id:         String(c.chat_id),
          name:       c.title,
          html:       "",     // we don't restore HTML — messages are stored as JSON
          isRedirect: c.source === "document_check_redirect",
        }));
      }
    } catch (err) { if (err.message !== "Session expired") console.error(err); }

    // ── MODE A: redirect from Document_check ──────────────────────────────
    if (sourceSessionId) {
      try {
        const res = await authorizedFetch(`${API_BASE_URL}/api/doc-check-sessions/${sourceSessionId}`);
        if (res.ok) {
          const docSession = await res.json();
          contextClauses   = docSession.defective_clauses || [];
          const newId      = String(Date.now());
          sessions.unshift({
            id: newId,
            name: `From: ${docSession.original_filename}`,
            html: "",
            isNew: true,
            isRedirect: true,
          });
          currentId = newId;
          dom.chatNameEl.textContent = `Clause Advisor — ${docSession.original_filename}`;
          dom.chatWindow.innerHTML   = "";
          if (contextClauses.length > 0) {
            dom.chatWindow.insertAdjacentHTML("afterbegin",
              buildImportedBanner(contextClauses, docSession.original_filename));
          }
        }
      } catch (err) { if (err.message !== "Session expired") console.error("Import failed:", err); }
    } else {
      // ── MODE B: direct chat ───────────────────────────────────────────
      if (sessions.length === 0) {
        sessions = [{ id: String(Date.now()), name: "New Clause Chat", html: "", isNew: true, isRedirect: false }];
      }
      const targetId = new URLSearchParams(window.location.search).get("chat_id") || sessions[0]?.id;
      if (targetId) activateChat(targetId);
    }

    renderChatList();
  }

  applyTheme();
  initializePage();
});
