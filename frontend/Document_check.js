/**
 * Document_check.js
 * ─────────────────
 * Frontend for the "Document Health Check" feature.
 * Uploads a document file + doc_type to POST /api/document-check,
 * renders the returned health report in the chat window.
 * No chat history persistence — one-off reports.
 */
document.addEventListener("DOMContentLoaded", async () => {
  const token = localStorage.getItem("access_token");
  const API_BASE_URL = "http://127.0.0.1:8000";

  const EMPTY_CHAT_HTML = `
    <div id="emptyChat" class="empty-chat-container">
        <div class="empty-chat-logo">LawDecodes</div>
        <h2>Document Health Check</h2>
        <p>Upload a legal document (DOCX, PDF, TXT, or image) to get a full compliance report — clause detection, classification, compliance issues, and missing clause analysis.</p>
    </div>`;

  // --- DOM REFS ---
  const dom = {
    chatWindow: document.getElementById("chatWindow"),
    chatNameEl: document.getElementById("chatName"),
    chatList: document.getElementById("chatList"),
    newChatBtn: document.getElementById("newChatBtn"),
    chatForm: document.getElementById("chatInputForm"),
    chatInput: document.getElementById("chatInput"),
    fileInput: document.getElementById("fileInput"),
    docTypeSelect: document.getElementById("docTypeSelect"),
    exitBtn: document.getElementById("exitBtn"),
    saveStatusEl: document.getElementById("saveStatus"),
    themeToggleBtn: document.getElementById("theme-toggle-btn"),
    usernameDisplay: document.getElementById("username-display"),
  };

  // --- AUTH WRAPPER ---
  async function authorizedFetch(url, options = {}) {
    const defaultOptions = {
      headers: {
        Authorization: `Bearer ${token}`,
        ...options.headers,
      },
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

  // --- COPY BUTTON HANDLER ---
  dom.chatWindow.addEventListener("click", async (e) => {
    if (e.target.classList.contains("copy-btn")) {
      e.preventDefault();
      e.stopPropagation();
      const contentDiv = e.target.closest(".message-content").querySelector("div");
      if (contentDiv) {
        navigator.clipboard.writeText(contentDiv.textContent).then(() => {
          e.target.textContent = "Copied!";
          setTimeout(() => { e.target.textContent = "Copy"; }, 2000);
        });
      }
    }
  });

  // --- MESSAGE HELPERS ---
  function createMessageHTML(content, time, isUser = false, isTyping = false) {
    const userAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/><path d="M12 15C14.2091 15 16 13.2091 16 11C16 8.79086 14.2091 7 12 7C9.79086 7 8 8.79086 8 11C8 13.2091 9.79086 15 12 15Z" stroke="currentColor" stroke-width="1.5"/><path d="M19.0002 19.5C19.0002 16.4624 15.8662 14 12.0002 14C8.13418 14 5.00024 16.4624 5.00024 19.5" stroke="currentColor" stroke-width="1.5"/></svg>`;
    const assistantAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 8V4m0 0a1.5 1.5 0 100 3 1.5 1.5 0 000-3z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 14a2.5 2.5 0 100 5 2.5 2.5 0 000-5z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M17 12a5 5 0 10-10 0 5 5 0 0010 0z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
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

  function addAssistantReport(reportText, score, timeTaken) {
    const time = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });

    // Build score badge
    let scoreClass = "score-good";
    if (score < 50) scoreClass = "score-bad";
    else if (score < 75) scoreClass = "score-warn";

    const scoreBadge = `<div class="health-score-badge ${scoreClass}"><span class="score-label">Health Score</span><span class="score-value">${score}%</span></div>`;

    // Render report as markdown
    const renderedReport = marked.parse(reportText.replace(/═/g, "─").replace(/█/g, "▓").replace(/░/g, "░"));

    let timeBadge = "";
    if (timeTaken) {
      timeBadge = `<span class="time-badge">⏱ ${timeTaken}</span>`;
    }

    const content = `<div class="message-content">${scoreBadge}<div class="report-content">${renderedReport}</div>${timeBadge}<button type="button" class="copy-btn">Copy</button></div>`;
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

  // --- FILE UPLOAD HANDLER ---
  dom.fileInput.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (document.getElementById("emptyChat")) {
      dom.chatWindow.innerHTML = "";
    }

    const docType = dom.docTypeSelect ? dom.docTypeSelect.value : "employment_contract";
    addUserMessage(`📄 Uploading: ${file.name}\n📋 Document Type: ${docType.replace(/_/g, " ")}`);

    showTypingIndicator("Extracting text and running health check... This may take 30-60 seconds.");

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
      addAssistantReport(result.report_text, result.score, result.time_taken);
    } catch (error) {
      if (error.message !== "Session expired") {
        removeTypingIndicator();
        addAssistantReport(`❌ Error: ${error.message}`, 0, null);
      }
    }

    // Reset file input so same file can be re-uploaded
    dom.fileInput.value = "";
  });

  // --- TEXT QUERY HANDLER (ask about the report) ---
  dom.chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = dom.chatInput.value.trim();
    if (!query) return;

    addUserMessage(query);
    dom.chatInput.value = "";

    // For now, just prompt user to upload a file
    const time = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    const content = `<div class="message-content"><div>Please use the 📎 button to upload a document for analysis. Type queries are not supported in Document Health Check mode.</div></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", createMessageHTML(content, time, false));
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  });

  // --- NEW CHECK ---
  dom.newChatBtn.addEventListener("click", () => {
    dom.chatWindow.innerHTML = EMPTY_CHAT_HTML;
    dom.chatNameEl.textContent = "New Check";
  });

  // --- EXIT, THEME ---
  dom.exitBtn.addEventListener("click", (e) => {
    e.preventDefault();
    window.location.href = "./MainHomePage.html";
  });
  dom.themeToggleBtn.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-mode");
    localStorage.setItem("theme", isDark ? "dark" : "light");
  });
  function applyTheme() {
    if (localStorage.getItem("theme") === "dark") {
      document.body.classList.add("dark-mode");
    }
  }

  // --- INIT ---
  async function initializePage() {
    if (!token) {
      alert("Please log in first to access Document Health Check.");
      window.location.href = "./Login.html";
      return;
    }
    try {
      const profileRes = await authorizedFetch(`${API_BASE_URL}/api/profile`);
      if (profileRes.ok) {
        const profileData = await profileRes.json();
        dom.usernameDisplay.textContent = profileData.name || "User";
      }
    } catch (error) {
      if (error.message !== "Session expired") console.error(error);
    }
    dom.chatWindow.innerHTML = EMPTY_CHAT_HTML;
    dom.chatNameEl.textContent = "Document Health Check";
  }

  applyTheme();
  initializePage();
});
