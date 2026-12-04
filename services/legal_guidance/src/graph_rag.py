import networkx as nx, pickle, re
from pathlib import Path
from itertools import combinations

_THIS_DIR = Path(__file__).resolve().parent
GRAPH_FILE = str(_THIS_DIR.parent / "vector_store" / "legal_graph.pkl")

def build_legal_graph(chunks: list[dict]) -> nx.DiGraph:
    G = nx.DiGraph()
    for c in chunks:
        G.add_node(c["source_id"], **{
            "title": c["title"], "act": c["act"],
            "section_number": c["section_number"],
            "text": c["text"], "source_file": c["source_file"],
            "keywords": c.get("keywords", [])
        })

    by_act = {}
    for c in chunks:
        by_act.setdefault(c["act"], []).append(c["source_id"])
    for act, ids in by_act.items():
        for a, b in combinations(set(ids), 2):
            G.add_edge(a, b, relation="same_act")

    ref_re = re.compile(r"section\s+(\d+[\w\-]*)", re.IGNORECASE)
    act_re = re.compile(r"Act[,\s]+(\d{4})", re.IGNORECASE)
    num_to_id = {d["section_number"]: nid for nid, d in G.nodes(data=True)}

    for nid, data in G.nodes(data=True):
        text = data.get("text", "")
        for sec in ref_re.findall(text):
            target = num_to_id.get(sec)
            if target and target != nid:
                G.add_edge(nid, target, relation="references_section")
        for year in act_re.findall(text):
            for other, odata in G.nodes(data=True):
                if year in odata.get("act", "") and other != nid:
                    G.add_edge(nid, other, relation="cites_act")

    for nid, data in G.nodes(data=True):
        kws = " ".join(data.get("keywords", [])).lower()
        if "repeal" in kws or "amendment" in kws:
            for other, odata in G.nodes(data=True):
                if odata.get("act") != data.get("act") and other != nid:
                    G.add_edge(nid, other, relation="amends_or_repeals")

    Path(GRAPH_FILE).parent.mkdir(parents=True, exist_ok=True)
    with open(GRAPH_FILE, "wb") as f:
        pickle.dump(G, f)
    print(f"✅ Legal graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G

_cached_graph = None

def get_graph():
    global _cached_graph
    if _cached_graph is None and Path(GRAPH_FILE).exists():
        with open(GRAPH_FILE, "rb") as f:
            _cached_graph = pickle.load(f)
    return _cached_graph

def graph_expand(seed_ids: list[str], hops: int = 1, max_nodes: int = 10) -> list[dict]:
    G = get_graph()
    if G is None:
        return []
    visited  = set(seed_ids)
    frontier = set(seed_ids)
    for _ in range(hops):
        nxt = set()
        for node in frontier:
            if G.has_node(node):
                for neighbor in set(G.successors(node)) | set(G.predecessors(node)):
                    edge_data = G.get_edge_data(node, neighbor) or G.get_edge_data(neighbor, node) or {}
                    rel = edge_data.get("relation", "")
                    if rel != "same_act" and neighbor not in visited:
                        nxt.add(neighbor)
                        if len(visited) + len(nxt) >= max_nodes + len(seed_ids):
                            break
            if len(visited) + len(nxt) >= max_nodes + len(seed_ids):
                break
        visited  |= nxt
        frontier  = nxt
        if len(visited) >= max_nodes + len(seed_ids):
            break

    results = []
    for nid in list(visited - set(seed_ids))[:max_nodes]:
        if G.has_node(nid):
            d = G.nodes[nid]
            results.append({
                "source_id": nid, "title": d.get("title",""),
                "act": d.get("act",""), "section_number": d.get("section_number",""),
                "text": d.get("text",""), "source_file": d.get("source_file",""),
                "retrieval_type": "graph_hop",
                "semantic_score": "-", "keyword_score": "-",
                "fusion_score": "-", "rerank_score": "-"
            })
    return results
