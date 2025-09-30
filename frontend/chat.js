document.addEventListener("DOMContentLoaded", async () => {
  // --- GLOBAL VARIABLES & CONFIG ---
  let sessions = [];
  let currentId = null;
  let saveTimeout;
  const token = localStorage.getItem("access_token");
  const API_BASE_URL = "http://127.0.0.1:8000";

  // --- DOM ELEMENT REFERENCES ---
  const dom = {
    chatWindow: document.getElementById("chatWindow"),
    chatNameEl: document.getElementById("chatName"),
    chatList: document.getElementById("chatList"),
    newChatBtn: document.getElementById("newChatBtn"),
    fileInput: document.getElementById("fileInput"),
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
      // --- FINAL FIX ADDITION ---
      // This can help prevent reloads in edge cases by ensuring the browser
      // doesn't try to navigate away from the page on a fetch request.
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

  // --- FILE UPLOAD LOGIC ---
  dom.fileInput.addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await authorizedFetch(`${API_BASE_URL}/api/upload`, {
        method: "POST",
        body: formData,
      });
      if (!response.ok) throw new Error("File upload failed.");
      const result = await response.json();
      addFileMessageToChat(result.filePath, result.originalFilename);
      await saveCurrentChatToBackend();
    } catch (error) {
      if (error.message !== "Session expired") {
        console.error("Error uploading file:", error);
        alert("Could not upload file.");
      }
    } finally {
      e.target.value = "";
    }
  });

  // --- SUMMARIZE BUTTON LISTENER (Restored to original functionality) ---
  dom.chatWindow.addEventListener("click", async (e) => {
    e.preventDefault();
    e.stopPropagation();

    if (e.target.classList.contains("summarize-btn")) {
      const button = e.target;
      const filePath = button.dataset.filepath;
      button.textContent = "Processing...";
      button.disabled = true;

      try {
        const startResponse = await authorizedFetch(
          `${API_BASE_URL}/api/summarize`,
          {
            method: "POST",
            body: JSON.stringify({ filePath: filePath }),
          }
        );
        if (!startResponse.ok) {
          const err = await startResponse.json();
          throw new Error(err.detail || "Failed to start summarization.");
        }
        const startResult = await startResponse.json();
        const reportFilename = startResult.report_filename;
        if (!reportFilename) {
          throw new Error("Server did not provide a report filename to track.");
        }
        pollForResult(reportFilename, button);
      } catch (error) {
        if (error.message !== "Session expired") {
          console.error("Error starting summarization:", error);
          alert(`Error: ${error.message}`);
          button.textContent = "Summarize";
          button.disabled = false;
        }
      }
    }
  });

  // --- POLLING LOGIC FOR GETTING THE SUMMARY ---
  function pollForResult(reportFilename, buttonElement) {
    const maxRetries = 40;
    let retries = 0;
    const intervalId = setInterval(async () => {
      if (retries >= maxRetries) {
        clearInterval(intervalId);
        alert(
          "Summarization is taking a long time. The process is continuing in the background."
        );
        buttonElement.textContent = "Summarize";
        buttonElement.disabled = false;
        return;
      }
      try {
        const reportResponse = await authorizedFetch(
          `${API_BASE_URL}/api/get-report/${reportFilename}`
        );
        if (reportResponse.ok) {
          clearInterval(intervalId);
          const result = await reportResponse.json();
          addAssistantMessageToChat(result.summary);
          buttonElement.style.display = "none";
          await saveCurrentChatToBackend();
        } else if (reportResponse.status === 404) {
          retries++;
        } else {
          clearInterval(intervalId);
          const err = await reportResponse.json();
          throw new Error(err.detail || "Failed to fetch report.");
        }
      } catch (error) {
        if (error.message !== "Session expired") {
          clearInterval(intervalId);
          alert(`Error polling for summary: ${error.message}`);
          buttonElement.textContent = "Summarize";
          buttonElement.disabled = false;
        }
      }
    }, 3000);
  }

  // --- UI HELPER FUNCTIONS ---
  function addFileMessageToChat(filePath, originalFilename) {
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    const fileURL = `${API_BASE_URL}/${filePath.replace("backend/", "")}`;
    const fileHTML = `
            <div class="message user new-message attachment">
                <a href="${fileURL}" target="_blank" class="attachment-link">
                    <svg fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                    <span class="attachment-name">${originalFilename}</span>
                </a>
                <button type="button" class="summarize-btn" data-filepath="${filePath}">Summarize</button>
                <div class="message-time">${time}</div>
            </div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", fileHTML);
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }
  function addAssistantMessageToChat(text) {
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    const messageHTML = `<div class="message new-message"><div class="message-content"><pre>${text}</pre></div><div class="message-time">${time}</div></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", messageHTML);
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
  }

  // --- CORE CHAT FUNCTIONALITY ---
  dom.chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const txt = dom.chatInput.value.trim();
    if (!txt) return;
    if (txt === "/clear") {
      dom.chatWindow.innerHTML = "";
      await saveCurrentChatToBackend();
      dom.chatInput.value = "";
      return;
    }
    const time = new Date().toLocaleTimeString("en-US", {
      hour: "numeric",
      minute: "2-digit",
    });
    const messageHTML = `<div class="message user new-message"><div class="message-content">${txt}</div><div class="message-time">${time}</div></div>`;
    dom.chatWindow.insertAdjacentHTML("beforeend", messageHTML);
    const session = sessions.find((s) => s.id === currentId);
    dom.chatInput.value = "";
    dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    if (session && session.isNew) {
      const newTitle =
        txt.split(" ").slice(0, 5).join(" ") +
        (txt.split(" ").length > 5 ? "..." : "");
      session.name = newTitle.charAt(0).toUpperCase() + newTitle.slice(1);
      delete session.isNew;
      dom.chatNameEl.textContent = session.name;
      renderChatList();
    }
    await saveCurrentChatToBackend();
  });
  async function saveCurrentChatToBackend() {
    if (!token || !currentId) return;
    const session = sessions.find((s) => s.id === currentId);
    if (!session || session.isNew) return;
    session.html = dom.chatWindow.innerHTML;
    clearTimeout(saveTimeout);
    dom.saveStatusEl.textContent = "Saving...";
    dom.saveStatusEl.style.opacity = "1";
    try {
      await authorizedFetch(`${API_BASE_URL}/api/chats`, {
        method: "POST",
        body: JSON.stringify({
          chat_id: String(session.id),
          title: session.name,
          html_content: session.html,
        }),
      });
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
      const titleSpan = document.createElement("span");
      titleSpan.className = "chat-title";
      titleSpan.textContent = session.name;
      const deleteBtn = document.createElement("button");
      deleteBtn.className = "delete-chat-btn";
      deleteBtn.title = "Delete chat";
      deleteBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>`;
      li.appendChild(titleSpan);
      li.appendChild(deleteBtn);
      dom.chatList.appendChild(li);
    });
  }
  function activateChat(chatId) {
    currentId = String(chatId);
    const session = sessions.find((s) => String(s.id) === String(chatId));
    if (session) {
      dom.chatNameEl.textContent = session.name;
      dom.chatWindow.innerHTML = session.html || "";
      renderChatList();
      dom.chatWindow.scrollTop = dom.chatWindow.scrollHeight;
    }
  }
  async function initializePage() {
    if (!token) {
      window.location.href = "./Login.html";
      return;
    }
    try {
      const [profileRes, chatsRes] = await Promise.all([
        authorizedFetch(`${API_BASE_URL}/api/profile`),
        authorizedFetch(`${API_BASE_URL}/api/chats`),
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
                name: "New Chat",
                html: "",
                isNew: true,
              },
            ];
      const urlParams = new URLSearchParams(window.location.search);
      const chatIdToLoad = urlParams.get("chat_id");
      const targetId =
        chatIdToLoad && sessions.some((s) => s.id === chatIdToLoad)
          ? chatIdToLoad
          : sessions[0].id;
      activateChat(targetId);
    } catch (error) {
      if (error.message !== "Session expired") {
        console.error(error);
      }
    }
  }
  dom.newChatBtn.addEventListener("click", async () => {
    await saveCurrentChatToBackend();
    const newId = String(Date.now());
    sessions.unshift({ id: newId, name: "New Chat", html: "", isNew: true });
    activateChat(newId);
  });
  dom.chatList.addEventListener("click", async (e) => {
    const li = e.target.closest("li");
    if (!li) return;
    const clickedChatId = li.dataset.id;
    if (e.target.closest(".delete-chat-btn")) {
      if (confirm("Are you sure you want to permanently delete this chat?")) {
        try {
          await authorizedFetch(`${API_BASE_URL}/api/chats/${clickedChatId}`, {
            method: "DELETE",
          });
          sessions = sessions.filter((s) => s.id !== clickedChatId);
          if (currentId === clickedChatId) {
            const newActiveId = sessions.length > 0 ? sessions[0].id : null;
            if (newActiveId) {
              activateChat(newActiveId);
            } else {
              const newId = String(Date.now());
              sessions.unshift({
                id: newId,
                name: "New Chat",
                html: "",
                isNew: true,
              });
              activateChat(newId);
            }
          } else {
            renderChatList();
          }
        } catch (error) {
          if (error.message !== "Session expired") {
            console.error("Error deleting chat:", error);
            alert("Could not delete chat.");
          }
        }
      }
    } else if (clickedChatId !== currentId) {
      await saveCurrentChatToBackend();
      activateChat(clickedChatId);
    }
  });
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
