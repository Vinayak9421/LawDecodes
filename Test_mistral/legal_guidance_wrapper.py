"""
legal_guidance_wrapper.py
─────────────────────────
Thin, importable wrapper around the Test_mistral RAG pipeline.
Exposes `ask_legal_question(query)` for use by the FastAPI backend.
Does NOT modify query.py or any src/ modules.
"""

import os, sys


_THIS_DIR = os.path.dirname(os.path.abspath(__file__))

_saved_path = sys.path.copy()
_saved_cwd  = os.getcwd()

_sheltered = {}
for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        _sheltered[_key] = sys.modules.pop(_key)

sys.path.insert(0, _THIS_DIR)
os.chdir(_THIS_DIR)

from src.retriever           import hybrid_search, load_index
from src.reranker            import rerank
from src.generator           import generate_answer
from src.memory              import ConversationMemory
from src.cache               import SemanticCache
from src.graph_rag           import graph_expand
from src.query_expander      import resolve_and_expand
from src.hallucination_guard import check_faithfulness

_abs_vector_store = os.path.join(_THIS_DIR, "vector_store", "faiss_index")
_abs_cache_file   = os.path.join(_THIS_DIR, "vector_store", "semantic_cache.pkl")
_abs_graph_file   = os.path.join(_THIS_DIR, "vector_store", "legal_graph.pkl")
_abs_kb_dir       = os.path.join(_THIS_DIR, "knowledge_base")

hybrid_search.__globals__["VECTOR_STORE_PATH"] = _abs_vector_store
load_index.__defaults__ = (_abs_vector_store,)

SemanticCache._load.__globals__["CACHE_FILE"] = _abs_cache_file

graph_expand.__globals__["GRAPH_FILE"] = _abs_graph_file

for _key in list(sys.modules):
    if _key == "src" or _key.startswith("src."):
        sys.modules.pop(_key, None)
sys.modules.update(_sheltered)

sys.path[:] = _saved_path
os.chdir(_saved_cwd)

del _saved_path, _saved_cwd, _sheltered


_memory = ConversationMemory()
_cache  = SemanticCache()

_MULTI_HOP_TRIGGERS = [
    "override", "conflict", "both acts", "compared to",
    "difference between", "which act", "cross", "refer",
    "does it apply", "amendment", "repeal",
]


def _is_multi_hop(query: str) -> bool:
    q = query.lower()
    return any(t in q for t in _MULTI_HOP_TRIGGERS)


def ask_legal_question(query: str) -> dict:
    """
    Run the full RAG pipeline for a single legal query.

    Returns
    -------
    dict  with keys:
        answer       : str   – generated response text
        sources      : list  – source chunks used
        is_faithful  : bool  – hallucination guard verdict
    """

    cached_ans, cached_src, sim = _cache.lookup(query)
    if cached_ans:
        _memory.add("user", query)
        _memory.add("assistant", cached_ans)
        return {
            "answer": cached_ans,
            "sources": _format_sources(cached_src or []),
            "is_faithful": True,
        }

    expanded = resolve_and_expand(query, _memory)

    chunks = hybrid_search(expanded, top_k=8)
    if not chunks:
        fallback = (
            "Your question is outside the scope of my legal knowledge base. "
            "Try asking about a specific act, section, or legal provision."
        )
        return {"answer": fallback, "sources": [], "is_faithful": True}

    if _is_multi_hop(expanded):
        seed_ids   = list({c["source_id"] for c in chunks})
        graph_hits = graph_expand(seed_ids, hops=2)
        existing   = {c["source_id"] for c in chunks}
        chunks    += [g for g in graph_hits if g["source_id"] not in existing]

    chunks = rerank(expanded, chunks, top_k=4)

    _memory.update_entities(chunks)

    _memory.add("user", query)
    answer = generate_answer(query, chunks, _memory.get_context_string(), expanded)
    _memory.add("assistant", answer)

    guard = check_faithfulness(answer, chunks)

    if guard["is_faithful"]:
        _cache.save_entry(query, answer, chunks)

    return {
        "answer": answer,
        "sources": _format_sources(chunks),
        "is_faithful": guard["is_faithful"],
    }


def _format_sources(chunks: list[dict]) -> list[str]:
    """Return a list of human-readable source strings."""
    seen, out = set(), []
    for c in chunks:
        label = f"{c.get('act', '')} — Section {c.get('section_number', '')} — {c.get('title', '')}"
        if label not in seen:
            seen.add(label)
            out.append(label)
    return out
