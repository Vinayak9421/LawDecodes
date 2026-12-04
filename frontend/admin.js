/**
 * LawDecodes — Admin Dashboard & Knowledge Graph Controller
 */

const API_BASE = "http://127.0.0.1:8000";

let networkInstance = null;
let visNodes = null;
let visEdges = null;
let physicsEnabled = true;
let allUsersData = [];

document.addEventListener("DOMContentLoaded", async () => {
  // Check authorization
  const token = localStorage.getItem("access_token");
  if (!token) {
    alert("Admin authentication required. Please sign in.");
    window.location.href = "./Login.html";
    return;
  }

  // Bind UI Events
  initTabNavigation();
  initLogout();
  initUserFilter();

  // Load Dashboard Data in Parallel
  loadAdminMetrics(token);
  initKnowledgeGraph();
});

/* ==========================================================================
   1. TAB NAVIGATION
   ========================================================================== */
function initTabNavigation() {
  const tabBtns = document.querySelectorAll(".tab-btn");
  tabBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      tabBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");

      const targetTabId = btn.getAttribute("data-tab");
      document.querySelectorAll(".tab-pane").forEach(pane => {
        pane.classList.remove("active");
      });
      const targetPane = document.getElementById(targetTabId);
      if (targetPane) {
        targetPane.classList.add("active");
      }

      // If switching back to graph tab, re-fit view
      if (targetTabId === "tab-graph" && networkInstance) {
        setTimeout(() => networkInstance.fit({ animation: true }), 100);
      }
    });
  });
}

/* ==========================================================================
   2. LOGOUT HANDLER
   ========================================================================== */
function initLogout() {
  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      localStorage.removeItem("access_token");
      window.location.href = "./Login.html";
    });
  }
}

/* ==========================================================================
   3. ADMIN METRICS & USER ENGAGEMENT TABLE
   ========================================================================== */
async function loadAdminMetrics(token) {
  try {
    const res = await fetch(`${API_BASE}/api/admin/metrics`, {
      headers: {
        "Authorization": `Bearer ${token}`
      }
    });

    if (res.status === 401 || res.status === 403) {
      alert("Unauthorized: Admin credentials required.");
      localStorage.removeItem("access_token");
      window.location.href = "./Login.html";
      return;
    }

    if (!res.ok) {
      throw new Error("Failed to load metrics from server.");
    }

    const data = await res.json();

    // Populate KPIs
    document.getElementById("kpi-users").textContent = (data.total_users || 0).toLocaleString();
    document.getElementById("kpi-chats").textContent = (data.total_chats || 0).toLocaleString();
    document.getElementById("kpi-compliance").textContent = ((data.total_doc_checks || 0) + (data.total_clause_gens || 0)).toLocaleString();

    // Store and render table
    allUsersData = data.users || [];
    renderUsersTable(allUsersData);

  } catch (err) {
    console.warn("Could not fetch live metrics from API:", err);
    document.getElementById("usersTableBody").innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; color: var(--danger); padding: 2rem;">
          Could not load live user metrics. Please ensure the backend server is running.
        </td>
      </tr>
    `;
  }
}

function renderUsersTable(users) {
  const tbody = document.getElementById("usersTableBody");
  if (!tbody) return;

  if (!users || users.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; color: var(--text-faint); padding: 2rem;">
          No registered users found in database.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = users.map(u => {
    const initial = (u.username || "U").charAt(0).toUpperCase();
    return `
      <tr>
        <td>
          <div class="user-pill">
            <div class="user-avatar">${initial}</div>
            <strong>${escapeHtml(u.username)}</strong>
          </div>
        </td>
        <td style="color: var(--text-muted);">${escapeHtml(u.email || "N/A")}</td>
        <td><span class="counter-badge">${u.chat_count || 0}</span></td>
        <td><span style="color: #38bdf8; font-weight: 600;">${u.doc_check_count || 0}</span></td>
        <td><span style="color: #a78bfa; font-weight: 600;">${u.clause_gen_count || 0}</span></td>
        <td><strong>${u.total_activity || 0}</strong></td>
        <td style="font-size: 0.78rem; color: var(--text-faint);">${u.created_at || "N/A"}</td>
      </tr>
    `;
  }).join("");
}

function initUserFilter() {
  const filterInput = document.getElementById("userFilterInput");
  if (filterInput) {
    filterInput.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      if (!q) {
        renderUsersTable(allUsersData);
        return;
      }
      const filtered = allUsersData.filter(u => 
        (u.username && u.username.toLowerCase().includes(q)) ||
        (u.email && u.email.toLowerCase().includes(q))
      );
      renderUsersTable(filtered);
    });
  }
}

/* ==========================================================================
   4. INTERACTIVE VIS.JS KNOWLEDGE GRAPH
   ========================================================================== */
function initKnowledgeGraph() {
  let attempts = 0;
  const loaderText = document.getElementById("graphLoaderText");

  function tryBoot() {
    if (typeof nodes !== "undefined" && typeof edges !== "undefined" && typeof vis !== "undefined") {
      bootNetwork();
    } else if (attempts++ < 80) {
      if (loaderText && attempts % 10 === 0) {
        loaderText.textContent = `Loading statutory knowledge graph data... (${Math.round(attempts * 1.25)}%)`;
      }
      setTimeout(tryBoot, 100);
    } else {
      console.error("graph_data.js could not be loaded within timeout.");
      if (loaderText) loaderText.textContent = "Error: graph_data.js not found. Please refresh or check connection.";
    }
  }

  tryBoot();
}

function bootNetwork() {
  // Rewrap into Vis datasets
  visNodes = new vis.DataSet(nodes.get ? nodes.get() : nodes);
  visEdges = new vis.DataSet(edges.get ? edges.get() : edges);

  const nodeCount = visNodes.length;
  const edgeCount = visEdges.length;

  document.getElementById("kpi-graph-nodes").textContent = nodeCount.toLocaleString();
  document.getElementById("kpi-graph-edges").textContent = `${edgeCount.toLocaleString()} cross-statutory citations`;
  document.getElementById("lblNodeCount").textContent = nodeCount.toLocaleString();
  document.getElementById("lblEdgeCount").textContent = edgeCount.toLocaleString();

  // Populate Act Legend
  populateActLegend(visNodes);

  // Vis Network options matching LawDecodes theme
  const container = document.getElementById("mynetwork");
  const data = { nodes: visNodes, edges: visEdges };
  const options = {
    nodes: {
      shape: "dot",
      size: 16,
      font: {
        size: 11,
        color: "#ffffff",
        face: "Inter, sans-serif"
      },
      borderWidth: 1.5,
      borderWidthSelected: 3.5,
      shadow: {
        enabled: true,
        color: "rgba(0,0,0,0.7)",
        size: 8,
        x: 2,
        y: 2
      }
    },
    edges: {
      color: {
        color: "rgba(45, 212, 191, 0.25)",
        highlight: "#2dd4bf",
        hover: "#5eead4"
      },
      smooth: {
        type: "continuous",
        roundness: 0.35
      },
      arrows: {
        to: { enabled: true, scaleFactor: 0.5 }
      }
    },
    physics: {
      enabled: true,
      solver: "forceAtlas2Based",
      forceAtlas2Based: {
        gravitationalConstant: -28,
        centralGravity: 0.005,
        springLength: 100,
        springConstant: 0.015,
        damping: 0.75,
        avoidOverlap: 0.25
      },
      stabilization: {
        enabled: true,
        iterations: 300,
        updateInterval: 10
      }
    },
    interaction: {
      hover: true,
      tooltipDelay: 150,
      hideEdgesOnDrag: true,
      keyboard: true,
      multiselect: true
    }
  };

  networkInstance = new vis.Network(container, data, options);

  // Loading Progress Bar
  const loader = document.getElementById("graphLoader");
  const bar = document.getElementById("graphProgressBar");
  const loaderText = document.getElementById("graphLoaderText");

  networkInstance.on("stabilizationProgress", (params) => {
    const pct = Math.round((params.iterations / params.total) * 100);
    if (bar) bar.style.width = `${pct}%`;
    if (loaderText) loaderText.textContent = `Stabilizing Legal Network... ${pct}%`;
  });

  networkInstance.once("stabilizationIterationsDone", () => {
    if (bar) bar.style.width = "100%";
    if (loaderText) loaderText.textContent = "Network Layout Ready!";
    networkInstance.setOptions({ physics: { enabled: false } });
    physicsEnabled = false;

    setTimeout(() => {
      if (loader) {
        loader.classList.add("done");
        setTimeout(() => loader.style.display = "none", 400);
      }
    }, 400);
  });

  // Node Selection / Click Event
  networkInstance.on("click", (params) => {
    if (params.nodes && params.nodes.length > 0) {
      const selectedId = params.nodes[0];
      const node = visNodes.get(selectedId);
      displayNodeInspector(node, selectedId);
    }
  });

  // Toolbar Actions
  initGraphToolbar();
}

/* ==========================================================================
   5. GRAPH TOOLBAR CONTROLS
   ========================================================================== */
function initGraphToolbar() {
  // Reset / Fit
  const btnFit = document.getElementById("btnFit");
  if (btnFit && networkInstance) {
    btnFit.addEventListener("click", () => {
      networkInstance.fit({ animation: true });
    });
  }

  // Toggle Physics
  const btnTogglePhysics = document.getElementById("btnTogglePhysics");
  if (btnTogglePhysics && networkInstance) {
    btnTogglePhysics.addEventListener("click", () => {
      physicsEnabled = !physicsEnabled;
      networkInstance.setOptions({ physics: { enabled: physicsEnabled } });
      btnTogglePhysics.textContent = physicsEnabled ? "Freeze Physics" : "Float Physics";
    });
  }

  // Search in Graph
  const searchInput = document.getElementById("graphSearchInput");
  if (searchInput && networkInstance) {
    searchInput.addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase().trim();
      if (!q) {
        networkInstance.fit({ animation: true });
        return;
      }

      const match = visNodes.get({
        filter: (n) => {
          const lbl = (n.label || "").toLowerCase();
          const title = (n.title || "").toLowerCase();
          const id = (n.id || "").toLowerCase();
          return lbl.includes(q) || title.includes(q) || id.includes(q);
        }
      });

      if (match.length > 0) {
        const targetNode = match[0];
        networkInstance.selectNodes([targetNode.id]);
        networkInstance.focus(targetNode.id, {
          scale: 1.4,
          animation: { duration: 600, easingFunction: "easeInOutQuad" }
        });
        displayNodeInspector(targetNode, targetNode.id);
      }
    });
  }
}

/* ==========================================================================
   6. ACT LEGEND & NODE INSPECTOR
   ========================================================================== */
function populateActLegend(nodesDataset) {
  const legendList = document.getElementById("legendList");
  if (!legendList) return;

  const actsMap = {};
  nodesDataset.forEach(n => {
    const actName = n.group || extractActFromId(n.id) || "Other Provisions";
    if (!actsMap[actName]) {
      actsMap[actName] = { count: 0, color: n.color || "#2dd4bf" };
    }
    actsMap[actName].count++;
  });

  const sortedActs = Object.entries(actsMap).sort((a, b) => b[1].count - a[1].count);

  legendList.innerHTML = sortedActs.map(([act, info]) => {
    return `
      <div class="legend-item" data-act="${escapeHtml(act)}">
        <span class="legend-dot" style="background: ${info.color};"></span>
        <span style="flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${escapeHtml(act)}</span>
        <span style="font-size: 0.7rem; color: var(--text-faint);">${info.count}</span>
      </div>
    `;
  }).join("");

  // Clicking an Act in the legend zooms into that cluster
  legendList.querySelectorAll(".legend-item").forEach(item => {
    item.addEventListener("click", () => {
      const act = item.getAttribute("data-act");
      if (!networkInstance) return;

      const actNodes = nodesDataset.get({
        filter: n => (n.group === act || extractActFromId(n.id) === act)
      });

      if (actNodes.length > 0) {
        const nodeIds = actNodes.map(n => n.id);
        networkInstance.selectNodes(nodeIds);
        networkInstance.fit({
          nodes: nodeIds,
          animation: { duration: 800, easingFunction: "easeInOutQuad" }
        });
      }
    });
  });
}

function displayNodeInspector(node, nodeId) {
  const inspector = document.getElementById("nodeInspector");
  if (!inspector || !node) return;

  const actName = node.group || extractActFromId(node.id) || "Statutory Act";
  const connectedEdges = visEdges ? visEdges.get({
    filter: e => e.from === nodeId || e.to === nodeId
  }) : [];

  let cleanText = node.title || node.label || "No text available.";
  cleanText = cleanText.replace(/<[^>]*>?/gm, " ").trim();

  inspector.innerHTML = `
    <div class="inspector-card">
      <h5>${escapeHtml(node.label || node.id)}</h5>
      <div style="font-size: 0.72rem; color: var(--accent); margin-bottom: 0.5rem; font-weight: 600;">
        ${escapeHtml(actName)}
      </div>
      <p style="max-height: 140px; overflow-y: auto;">${escapeHtml(cleanText.substring(0, 320))}...</p>
      <div class="meta-row">
        <span>Connected Citations:</span>
        <strong style="color: var(--accent);">${connectedEdges.length}</strong>
      </div>
    </div>
  `;
}

function extractActFromId(id) {
  if (!id || typeof id !== "string") return "";
  const parts = id.split("_sec_");
  return parts[0].replace(/_/g, " ");
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
