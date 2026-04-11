import pickle
from pyvis.network import Network
import networkx as nx

GRAPH_FILE = "vector_store/legal_graph.pkl"

with open(GRAPH_FILE, "rb") as f:
    G = pickle.load(f)

# ── Color map for ALL your KB acts ────────────────────────────────────────────
ACT_COLORS = {
    "Wages 2017":                                                    "#FF6B6B",
    "The Industrial Disputes Act 1947":                              "#4ECDC4",
    "The Minimum Wages Act 1948":                                    "#45B7D1",
    "The Code on Wages, 2019":                                       "#96CEB4",
    "The Industrial Employment":                                     "#FFEAA7",
    "The Payment of Gratuity Act 1972":                              "#FFB347",
    "Maternity Benefit Act 1961":                                    "#FF69B4",
    "Sexual Harassment of Women At Workplace Act 2013":              "#DA70D6",
    "The Apprentices Act 1961":                                      "#20B2AA",
    "The Insolvency And Bankruptcy Code 2016":                       "#B0C4DE",
    "The Inter-State Migrant Workmen Regulation Of Employment And Conditions Of Service Act 1979": "#F0E68C",
    "Payment of Wages 1937":                                         "#FFA07A",
}
DEFAULT_COLOR = "#9B9BC8"

net = Network(
    height="900px",
    width="100%",
    bgcolor="#1a1a2e",
    font_color="white",
    heading="LawDecodes - Legal Knowledge Graph"
)

# ── Add top 250 most connected nodes ──────────────────────────────────────────
top_nodes = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:250]
subgraph  = G.subgraph(top_nodes)

for node, data in subgraph.nodes(data=True):
    act    = data.get("act", "")
    color  = ACT_COLORS.get(act, DEFAULT_COLOR)
    degree = subgraph.degree(node)

    # Clean text for tooltip — remove non-ASCII characters to avoid encode errors
    raw_text  = data.get("text", "")
    safe_text = raw_text.encode("ascii", errors="replace").decode("ascii")[:250]
    safe_title = data.get("title", "").encode("ascii", errors="replace").decode("ascii")
    safe_act   = act.encode("ascii", errors="replace").decode("ascii")

    net.add_node(
        node,
        label=f"s{data.get('section_number', '')}",
        title=(
            f"<b>{safe_act}</b><br>"
            f"Section {data.get('section_number', '')}: {safe_title}<br><br>"
            f"<i>{safe_text}...</i>"
        ),
        color=color,
        size=max(10, min(45, degree * 2)),
        font={"size": 11, "color": "white"}
    )

# ── Edge colors by relation type ──────────────────────────────────────────────
EDGE_COLORS = {
    "references_section": "#FF6B6B",
    "same_act":           "#333355",
    "cites_act":          "#FFD700",
    "amends_or_repeals":  "#FF4500",
    "next_section":       "#666688",
    "prev_section":       "#666688",
}

for src, tgt, data in subgraph.edges(data=True):
    relation = data.get("relation", "related")
    is_important = relation in ["references_section", "amends_or_repeals", "cites_act"]
    net.add_edge(
        src, tgt,
        title=relation,
        color=EDGE_COLORS.get(relation, "#888888"),
        width=3 if is_important else 1,
        arrows="to" if is_important else ""
    )

# ── Physics layout ─────────────────────────────────────────────────────────────
net.set_options("""
{
  "physics": {
    "forceAtlas2Based": {
      "gravitationalConstant": -80,
      "centralGravity": 0.01,
      "springLength": 120,
      "springConstant": 0.08
    },
    "solver": "forceAtlas2Based",
    "stabilization": { "iterations": 200 }
  },
  "interaction": {
    "hover": true,
    "tooltipDelay": 100,
    "navigationButtons": true,
    "keyboard": true,
    "zoomView": true
  },
  "edges": {
    "smooth": { "type": "continuous" }
  }
}
""")

# ── FIX: Write HTML manually with UTF-8 encoding (fixes Windows cp1252 error) ──
OUTPUT = "legal_graph.html"
html_content = net.generate_html()

with open(OUTPUT, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Graph nodes : {subgraph.number_of_nodes()}")
print(f"Graph edges : {subgraph.number_of_edges()}")
print(f"Saved to    : {OUTPUT}")
print(f"Open legal_graph.html in Chrome or Edge")
