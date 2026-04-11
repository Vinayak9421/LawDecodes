/**
 * Document_check.js  (revamped)
 * ──────────────────────────────
 * – Uploads document to POST /api/document-check
 * – Auto-saves result to MongoDB (handled server-side, returns session_id)
 * – Loads session history sidebar from GET /api/doc-check-sessions
 * – After report: shows "Fix Defective Clauses" banner if violations exist
 */
document.addEventListener("DOMContentLoaded", async () => {
  const token = localStorage.getItem("access_token");
  const API_BASE_URL = "http://127.0.0.1:8000";

  const EMPTY_CHAT_HTML = `
    <div id="emptyChat" class="empty-chat-container">
        <div class="empty-chat-logo">LawDecodes</div>
        <h2>Document Health Check</h2>
        <p>Upload a legal document (DOCX, PDF, TXT) to get a full compliance report — clause detection, classification, violations, and missing clause analysis.</p>
        <label class="upload-cta-btn" for="fileInput">
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path></svg>
          Upload Document
        </label>
    </div>`;

  // --- DOM REFS ---
  const dom = {
    chatWindow:       document.getElementById("chatWindow"),
    chatNameEl:       document.getElementById("chatName"),
    chatList:         document.getElementById("chatList"),
    newChatBtn:       document.getElementById("newChatBtn"),
    chatForm:         document.getElementById("chatInputForm"),
    fileInput:        document.getElementById("fileInput"),
    docTypeSelect:    document.getElementById("docTypeSelect"),
    exitBtn:          document.getElementById("exitBtn"),
    saveStatusEl:     document.getElementById("saveStatus"),
    themeToggleBtn:   document.getElementById("theme-toggle-btn"),
    usernameDisplay:  document.getElementById("username-display"),
  };

  // --- AUTH WRAPPER ---
  async function authorizedFetch(url, options = {}) {
    const defaultOptions = {
      headers: { Authorization: `Bearer ${token}`, ...options.headers },
    };
    if (options.body instanceof FormData) {
      delete defaultOptions.headers["Content-Type"];
    } else if (!options.headers?.["Content-Type"]) {
      defaultOptions.headers["Content-Type"] = "application/json";
    }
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

  function addUserMessage(text) {
    const time = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    const content = `<div class="message-content"><pre>${text}</pre></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", createMessageHTML(content, time, true));
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }

  function addAssistantReport(reportText, score, timeTaken, sessionId, defectiveCount) {
    const time = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });

    let scoreClass = "score-good";
    if (score < 50) scoreClass = "score-bad";
    else if (score < 75) scoreClass = "score-warn";

    const scoreBadge = `<div class="health-score-badge ${scoreClass}"><span class="score-label">Health Score</span><span class="score-value">${score}%</span></div>`;
    const renderedReport = marked.parse(reportText.replace(/═/g, "─").replace(/█/g, "▓"));
    const timeBadge = timeTaken ? `<span class="time-badge">⏱ ${timeTaken}</span>` : "";

    // "Fix defective clauses" banner — shown only if there are defects and we have a session_id
    let clauseBanner = "";
    if (sessionId && defectiveCount > 0) {
      clauseBanner = `
        <div class="clause-gen-banner">
          <p>⚡ <strong>${defectiveCount} defective clause${defectiveCount > 1 ? "s" : ""}</strong> were flagged. Get legal guidance on how to interpret them.</p>
          <a href="./Clause_generation.html?session_id=${sessionId}" class="clause-gen-btn">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
            Analyse Defective Clauses →
          </a>
        </div>`;
    }

    const content = `<div class="message-content">${scoreBadge}<div class="report-content">${renderedReport}</div>${timeBadge}<button type="button" class="copy-btn">Copy</button>${clauseBanner}</div>`;
    const tempDiv = document.createElement("div");
    tempDiv.innerHTML = createMessageHTML(content, time, false);
    dom.chatWindow.appendChild(tempDiv.firstElementChild);
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    hljs.highlightAll();
  }

  function showTypingIndicator(msg = "Analyzing document... This may take a minute.") {
    const time = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    const content = `<div class="typing-indicator"><span></span><span></span><span></span></div><div class="typing-label">${msg}</div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", createMessageHTML(content, time, false, true));
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }

  function removeTypingIndicator() {
    const indicator = dom.chatWindow.querySelector(".typing-indicator");
    if (indicator) indicator.closest(".message-wrapper").remove();
  }

  // --- SIDEBAR: load history ---
  async function loadHistory() {
    try {
      const res = await authorizedFetch(`${API_BASE_URL}/api/doc-check-sessions`);
      if (!res.ok) return;
      const sessions = await res.json();
      dom.chatList.innerHTML = "";
      sessions.forEach(s => {
        const scoreClass = s.score >= 75 ? "hs-good" : s.score >= 50 ? "hs-warn" : "hs-bad";
        const date = new Date(s.created_at).toLocaleDateString("en-IN", { day: "numeric", month: "short" });
        const li = document.createElement("li");
        li.dataset.sessionId = s.session_id;
        li.innerHTML = `
          <span class="chat-title">
            ${s.original_filename}
            <span class="history-score ${scoreClass}">${s.score}%</span>
            <small style="display:block;font-size:0.68rem;opacity:0.6;margin-top:1px;">${date}</small>
          </span>
          <button class="delete-chat-btn" title="Delete">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
          </button>`;
        dom.chatList.appendChild(li);
      });
    } catch (e) {
      if (e.message !== "Session expired") console.error("History load error:", e);
    }
  }

  // --- SIDEBAR: click to reload session ---
  dom.chatList.addEventListener("click", async (e) => {
    const li = e.target.closest("li");
    if (!li) return;
    const sid = li.dataset.sessionId;

    if (e.target.closest(".delete-chat-btn")) {
      if (!confirm("Delete this session?")) return;
      try {
        await authorizedFetch(`${API_BASE_URL}/api/doc-check-sessions/${sid}`, { method: "DELETE" });
        li.remove();
      } catch (err) {
        if (err.message !== "Session expired") alert("Could not delete.");
      }
      return;
    }

    // Reload session report
    try {
      const res = await authorizedFetch(`${API_BASE_URL}/api/doc-check-sessions/${sid}`);
      if (!res.ok) throw new Error("Not found");
      const session = await res.json();
      dom.chatWindow.innerHTML = "";
      dom.chatNameEl.textContent = session.original_filename;
      addAssistantReport(session.report_text, session.score, session.time_taken, session.session_id, session.defective_clauses?.length || 0);
    } catch (err) {
      if (err.message !== "Session expired") alert("Could not load session.");
    }
  });

  // --- COPY BUTTON ---
  dom.chatWindow.addEventListener("click", (e) => {
    if (e.target.classList.contains("copy-btn")) {
      const contentDiv = e.target.closest(".message-content").querySelector("div");
      if (contentDiv) {
        navigator.clipboard.writeText(contentDiv.textContent).then(() => {
          e.target.textContent = "Copied!";
          setTimeout(() => { e.target.textContent = "Copy"; }, 2000);
        });
      }
    }
  });

  // --- FILE UPLOAD ---
  dom.fileInput.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (document.getElementById("emptyChat")) dom.chatWindow.innerHTML = "";

    const docType = dom.docTypeSelect?.value || "employment_contract";
    addUserMessage(`📄 Uploading: ${file.name}\n📋 Type: ${docType.replace(/_/g, " ")}`);
    showTypingIndicator("Extracting text and running health check... This may take 30-180 seconds.");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("doc_type", docType);

    try {
      const response = await authorizedFetch(`${API_BASE_URL}/api/document-check`, {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const err = await response.json().catch(() => ({}));
        throw new Error(err.detail || "Document check failed.");
      }
      const result = await response.json();
      removeTypingIndicator();
      dom.chatNameEl.textContent = file.name;
      dom.saveStatusEl.textContent = "Saved";
      setTimeout(() => { dom.saveStatusEl.style.opacity = "0"; }, 2500);
      addAssistantReport(result.report_text, result.score, result.time_taken, result.session_id, result.defective_count || 0);
      await loadHistory(); // refresh sidebar
    } catch (error) {
      if (error.message !== "Session expired") {
        removeTypingIndicator();
        addAssistantReport(`❌ Error: ${error.message}`, 0, null, null, 0);
      }
    }
    dom.fileInput.value = "";
  });

  // --- NEW CHECK ---
  dom.newChatBtn.addEventListener("click", () => {
    dom.chatWindow.innerHTML = EMPTY_CHAT_HTML;
    dom.chatNameEl.textContent = "Document Health Check";
    dom.saveStatusEl.textContent = "";
  });

  // --- EXIT + THEME ---
  dom.exitBtn.addEventListener("click", (e) => { e.preventDefault(); window.location.href = "./MainHomePage.html"; });
  dom.themeToggleBtn.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-mode");
    localStorage.setItem("theme", isDark ? "dark" : "light");
  });
  function applyTheme() { if (localStorage.getItem("theme") === "dark") document.body.classList.add("dark-mode"); }

  // --- INIT ---
  async function initializePage() {
    if (!token) { window.location.href = "./Login.html"; return; }
    try {
      const profileRes = await authorizedFetch(`${API_BASE_URL}/api/profile`);
      if (profileRes.ok) {
        const pd = await profileRes.json();
        dom.usernameDisplay.textContent = pd.name || "User";
      }
    } catch (e) { if (e.message !== "Session expired") console.error(e); }
    dom.chatWindow.innerHTML = EMPTY_CHAT_HTML;
    await loadHistory();
  }

  applyTheme();
  initializePage();
});
