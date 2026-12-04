/**
 * Legal_chat.js
 * ─────────────
 * Chat interface for the "Legal Guidance Chat" feature.
 * Modeled after chat.js but simplified:
 *   – No file upload / paste-text / document processing / comparison modal
 *   – Sends queries to POST /legal-guidance-chat
 *   – Uses /api/legal-chats endpoints (tagged chat_type: "legal_guidance")
 *   – Displays AI response + time-taken badge
 */
document.addEventListener("DOMContentLoaded", async () => {
  // --- GLOBAL VARIABLES & CONFIG ---
  let sessions = [];
  let currentId = null;
  let saveTimeout;
  const token = localStorage.getItem("access_token");
  const API_BASE_URL = "http://127.0.0.1:8000";

  const EMPTY_CHAT_HTML = `
    <div id="emptyChat" class="empty-chat-container">
        <div class="empty-chat-logo">LawDecodes</div>
        <h2>Legal Guidance Chat</h2>
        <p>Ask any question about Indian labour law. I'll find relevant acts, sections, and provisions for you.</p>
    </div>`;

  // --- DOM ELEMENT REFERENCES ---
  const dom = {
    chatWindow: document.getElementById("chatWindow"),
    chatNameEl: document.getElementById("chatName"),
    chatList: document.getElementById("chatList"),
    newChatBtn: document.getElementById("newChatBtn"),
    chatForm: document.getElementById("chatInputForm"),
    chatInput: document.getElementById("chatInput"),
    exitBtn: document.getElementById("exitBtn"),
    saveStatusEl: document.getElementById("saveStatus"),
    themeToggleBtn: document.getElementById("theme-toggle-btn"),
    usernameDisplay: document.getElementById("username-display"),
  };

  // --- API WRAPPER FOR AUTHENTICATION & ERROR HANDLING ---
  async function authorizedFetch(url, options = {}) {
    const defaultOptions = {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
        ...options.headers,
      },
      keepalive: true,
    };
    if (options.body instanceof FormData) {
      delete defaultOptions.headers["Content-Type"];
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

  // --- UNIFIED CLICK LISTENER FOR COPY BUTTONS ---
  dom.chatWindow.addEventListener("click", async (e) => {
    if (e.target.tagName === "BUTTON") {
      e.preventDefault();
      e.stopPropagation();
    }
    if (e.target.classList.contains("copy-btn")) {
      const contentDiv = e.target
        .closest(".message-content")
        .querySelector("div");
      if (contentDiv) {
        navigator.clipboard
          .writeText(contentDiv.textContent)
          .then(() => {
            e.target.textContent = "Copied!";
            setTimeout(() => {
              e.target.textContent = "Copy";
            }, 2000);
          })
          .catch((err) => console.error("Failed to copy text: ", err));
      }
    }
  });

  // --- UI HELPER FUNCTIONS ---
  function createMessageHTML(content, time, isUser = false, isTyping = false) {
    const userAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/><path d="M12 15C14.2091 15 16 13.2091 16 11C16 8.79086 14.2091 7 12 7C9.79086 7 8 8.79086 8 11C8 13.2091 9.79086 15 12 15Z" stroke="currentColor" stroke-width="1.5"/><path d="M19.0002 19.5C19.0002 16.4624 15.8662 14 12.0002 14C8.13418 14 5.00024 16.4624 5.00024 19.5" stroke="currentColor" stroke-width="1.5"/></svg>`;
    const assistantAvatar = `<svg class="avatar" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 8V4m0 0a1.5 1.5 0 100 3 1.5 1.5 0 000-3z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 14a2.5 2.5 0 100 5 2.5 2.5 0 000-5z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M17 12a5 5 0 10-10 0 5 5 0 0010 0z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
    const wrapperClass = isUser
      ? "message-wrapper user"
      : "message-wrapper assistant";
    const messageClass = isTyping ? "message typing-message" : "message";
    return `<div class="${wrapperClass}"><div class="message-avatar">${
      isUser ? userAvatar : assistantAvatar
    }</div><div class="message-body"><div class="${messageClass}">${content}</div><div class="message-time">${time}</div></div></div>`;
  }

  function addAssistantMessageToChat(text, sources, timeTaken) {
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    let fullText = text || "";

    // Append sources if available
    if (Array.isArray(sources) && sources.length > 0) {
      fullText += `\n\n**Sources:**\n${sources
        .filter((s) => s)
        .map((s) => `- ${s}`)
        .join("\n")}`;
    }

    const renderedHTML = marked.parse(fullText);

    // Build time-taken badge if provided
    let timeBadge = "";
    if (timeTaken) {
      timeBadge = `<span class="time-badge" title="Response time">⏱ ${timeTaken}</span>`;
    }

    const content = `<div class="message-content"><div>${renderedHTML}</div>${timeBadge}<button type="button" class="copy-btn">Copy</button></div>`;
    const tempDiv = document.createElement("div");
    tempDiv.innerHTML = createMessageHTML(content, time, false);
    const messageElement = tempDiv.firstElementChild;
    dom.chatWindow.appendChild(messageElement);
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    hljs.highlightAll();
    return messageElement.querySelector(".message-content");
  }

  function showTypingIndicator() {
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    const content = `<div class="typing-indicator"><span></span><span></span><span></span></div>`;
    dom.chatWindow.insertAdjacentHTML(
      "beforeend",
      createMessageHTML(content, time, false, true)
    );
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }

  function removeTypingIndicator() {
    const indicator = dom.chatWindow.querySelector(".typing-indicator");
    if (indicator) {
      indicator.closest(".message-wrapper").remove();
    }
  }

  // --- CHAT FORM SUBMISSION ---
  dom.chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = dom.chatInput.value.trim();
    if (!query) return;

    const isPotentiallyNewChat =
      !dom.chatWindow.querySelector(".message-wrapper");
    if (document.getElementById("emptyChat")) {
      dom.chatWindow.innerHTML = "";
    }

    // Add user message
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    const content = `<div class="message-content"><pre>${query}</pre></div>`;
    dom.chatWindow.insertAdjacentHTML(
      "beforeend",
      createMessageHTML(content, time, true)
    );
    dom.chatInput.value = "";
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;

    if (isPotentiallyNewChat) {
      await saveCurrentChatToBackend();
    }

    // Send to Legal Guidance endpoint
    showTypingIndicator();
    try {
      const response = await authorizedFetch(
        `${API_BASE_URL}/legal-guidance-chat`,
        {
          method: "POST",
          body: JSON.stringify({ query: query }),
        }
      );
      if (!response.ok) {
        throw new Error(
          (await response.json()).detail || "Failed to get answer."
        );
      }
      const result = await response.json();
      removeTypingIndicator();
      addAssistantMessageToChat(
        result.answer,
        result.sources,
        result.time_taken
      );
    } catch (error) {
      if (error.message !== "Session expired") {
        removeTypingIndicator();
        addAssistantMessageToChat(
          `Sorry, I encountered an error: ${error.message}`
        );
      }
    }
    await saveCurrentChatToBackend();
  });

  // --- CORE CHAT & PAGE MANAGEMENT FUNCTIONS ---
  async function saveCurrentChatToBackend() {
    if (!token || !currentId) return;
    const session = sessions.find((s) => s.id === currentId);
    if (!session || !dom.chatWindow.querySelector(".message-wrapper")) return;

    session.html = dom.chatWindow.innerHTML;

    if (session.isNew) {
      let newTitle = "Legal Chat";
      const firstUserMessageText = dom.chatWindow.querySelector(
        ".message-wrapper.user .message-content pre"
      );
      if (firstUserMessageText) {
        newTitle = firstUserMessageText.textContent;
      }
      session.name =
        newTitle.length > 35 ? `${newTitle.substring(0, 35)}...` : newTitle;
      dom.chatNameEl.textContent = session.name;
    }

    clearTimeout(saveTimeout);
    dom.saveStatusEl.textContent = "Saving...";
    dom.saveStatusEl.style.opacity = "1";
    try {
      await authorizedFetch(`${API_BASE_URL}/api/legal-chats`, {
        method: "POST",
        body: JSON.stringify({
          chat_id: String(session.id),
          title: session.name,
          html_content: session.html,
        }),
      });
      if (session.isNew) {
        session.isNew = false;
        renderChatList();
      }
      dom.saveStatusEl.textContent = "All changes saved";
      saveTimeout = setTimeout(() => {
        dom.saveStatusEl.style.opacity = "0";
      }, 2000);
    } catch (error) {
      if (error.message !== "Session expired") {
        console.error("Error saving chat:", error);
        dom.saveStatusEl.textContent = "Error saving";
      }
    }
  }

  function renderChatList() {
    dom.chatList.innerHTML = "";
    sessions.forEach((session) => {
      const li = document.createElement("li");
      li.dataset.id = String(session.id);
      if (String(session.id) === String(currentId)) li.classList.add("active");
      li.innerHTML = `<span class="chat-title">${session.name}</span><button class="delete-chat-btn" title="Delete chat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg></button>`;
      dom.chatList.appendChild(li);
    });
  }

  function activateChat(chatId) {
    currentId = String(chatId);
    const session = sessions.find((s) => String(s.id) === String(chatId));
    if (session) {
      dom.chatNameEl.textContent = session.name;
      dom.chatWindow.innerHTML = session.html || EMPTY_CHAT_HTML;
      renderChatList();
      dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    }
  }

  async function initializePage() {
    if (!token) {
      alert("Please log in first to access Legal Advice Chat.");
      window.location.href = "./Login.html";
      return;
    }
    try {
      const [profileRes, chatsRes] = await Promise.all([
        authorizedFetch(`${API_BASE_URL}/api/profile`),
        authorizedFetch(`${API_BASE_URL}/api/legal-chats`),
      ]);
      if (!profileRes.ok || !chatsRes.ok)
        throw new Error("Failed to load user data");
      const profileData = await profileRes.json();
      dom.usernameDisplay.textContent = profileData.name || "User";
      const savedChats = await chatsRes.json();
      sessions =
        savedChats.length > 0
          ? savedChats.map((c) => ({
              id: String(c.chat_id),
              name: c.title,
              html: c.html_content,
            }))
          : [
              {
                id: String(Date.now()),
                name: "New Legal Chat",
                html: "",
                isNew: true,
              },
            ];
      const targetId =
        new URLSearchParams(window.location.search).get("chat_id") ||
        sessions[0]?.id;
      if (targetId) activateChat(targetId);
    } catch (error) {
      if (error.message !== "Session expired") {
        console.error(error);
      }
    }
  }

  // --- SIDEBAR EVENT LISTENERS ---
  dom.newChatBtn.addEventListener("click", async () => {
    await saveCurrentChatToBackend();
    const newId = String(Date.now());
    sessions.unshift({
      id: newId,
      name: "New Legal Chat",
      html: "",
      isNew: true,
    });
    activateChat(newId);
  });

  dom.chatList.addEventListener("click", async (e) => {
    const li = e.target.closest("li");
    if (!li) return;
    const clickedChatId = li.dataset.id;
    if (e.target.closest(".delete-chat-btn")) {
      if (confirm("Are you sure you want to permanently delete this chat?")) {
        try {
          await authorizedFetch(
            `${API_BASE_URL}/api/legal-chats/${clickedChatId}`,
            { method: "DELETE" }
          );
          sessions = sessions.filter((s) => s.id !== clickedChatId);
          if (currentId === clickedChatId) {
            const newActiveId = sessions[0]?.id;
            if (newActiveId) {
              activateChat(newActiveId);
            } else {
              dom.newChatBtn.click();
            }
          } else {
            renderChatList();
          }
        } catch (error) {
          if (error.message !== "Session expired") {
            alert("Could not delete chat.");
          }
        }
      }
    } else if (clickedChatId !== currentId) {
      await saveCurrentChatToBackend();
      activateChat(clickedChatId);
    }
  });

  // --- EXIT, THEME, AND VISIBILITY ---
  dom.exitBtn.addEventListener("click", async (e) => {
    e.preventDefault();
    await saveCurrentChatToBackend();
    window.location.href = "./MainHomePage.html";
  });
  dom.themeToggleBtn.addEventListener("click", () => {
    const isDark = document.body.classList.toggle("dark-mode");
    localStorage.setItem("theme", isDark ? "dark" : "light");
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") {
      saveCurrentChatToBackend();
    }
  });
  function applyTheme() {
    if (localStorage.getItem("theme") === "dark") {
      document.body.classList.add("dark-mode");
    }
  }

  applyTheme();
  initializePage();
});
