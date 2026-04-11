import networkx as nx, pickle, re
from pathlib import Path
from itertools import combinations

GRAPH_FILE = "vector_store/legal_graph.pkl"

def build_legal_graph(chunks: list[dict]) -> nx.DiGraph:
    G = nx.DiGraph()
    for c in chunks:
        G.add_node(c["source_id"], **{
            "title": c["title"], "act": c["act"],
            "section_number": c["section_number"],
            "text": c["text"], "source_file": c["source_file"],
            "keywords": c.get("keywords", [])
        })

    # Edge: sibling sections in same act
    by_act = {}
    for c in chunks:
        by_act.setdefault(c["act"], []).append(c["source_id"])
    for act, ids in by_act.items():
        for a, b in combinations(set(ids), 2):
            G.add_edge(a, b, relation="same_act")

    # Edge: cross-references in text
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

    # Edge: amendment/repeal keyword links
    for nid, data in G.nodes(data=True):
        kws = " ".join(data.get("keywords", [])).lower()
        if "repeal" in kws or "amendment" in kws:
            for other, odata in G.nodes(data=True):
                if odata.get("act") != data.get("act") and other != nid:
                    G.add_edge(nid, other, relation="amends_or_repeals")

    with open(GRAPH_FILE, "wb") as f:
        pickle.dump(G, f)
    print(f"✅ Legal graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    return G

def graph_expand(seed_ids: list[str], hops: int = 2) -> list[dict]:
    with open(GRAPH_FILE, "rb") as f:
        G = pickle.load(f)
    visited  = set(seed_ids)
    frontier = set(seed_ids)
    for _ in range(hops):
        nxt = set()
        for node in frontier:
            if G.has_node(node):
                nxt |= (set(G.successors(node)) | set(G.predecessors(node))) - visited
        visited  |= nxt
        frontier  = nxt
    results = []
    for nid in visited - set(seed_ids):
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
