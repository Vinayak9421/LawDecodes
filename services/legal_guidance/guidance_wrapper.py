"""
guidance_wrapper.py
───────────────────
Clean wrapper for the Legal Guidance Graph RAG + CAG pipeline.
No sys.modules patching needed — src/ is now under services.legal_guidance.src,
which does not collide with services.document_analysis.document_rag.src.
"""

import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_THIS_DIR = Path(__file__).resolve().parent

_abs_vector_store = str(_THIS_DIR / "vector_store" / "faiss_index")
_abs_cache_file   = str(_THIS_DIR / "vector_store" / "semantic_cache.pkl")
_abs_graph_file   = str(_THIS_DIR / "vector_store" / "legal_graph.pkl")
_abs_kb_dir       = str(_THIS_DIR.parent.parent / "knowledge_base" / "acts")

os.environ.setdefault("VECTOR_STORE_PATH", _abs_vector_store)
os.environ.setdefault("KNOWLEDGE_BASE_DIR", _abs_kb_dir)

from services.legal_guidance.src.retriever           import hybrid_search, load_index
from services.legal_guidance.src.reranker            import rerank
from services.legal_guidance.src.generator           import generate_answer
from services.legal_guidance.src.memory              import ConversationMemory
from services.legal_guidance.src.cache               import SemanticCache
from services.legal_guidance.src.graph_rag           import graph_expand
from services.legal_guidance.src.query_expander      import resolve_and_expand
from services.legal_guidance.src.hallucination_guard import check_faithfulness

hybrid_search.__globals__["VECTOR_STORE_PATH"] = _abs_vector_store
load_index.__defaults__ = (_abs_vector_store,)
SemanticCache._load.__globals__["CACHE_FILE"]  = _abs_cache_file
graph_expand.__globals__["GRAPH_FILE"]         = _abs_graph_file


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
    is_cached_refusal = cached_ans and (
        "not available in my current knowledge base" in cached_ans.lower()
        or "information is not available" in cached_ans.lower()
    )
    if cached_ans and not is_cached_refusal:
        _memory.add("user", query)
        _memory.add("assistant", cached_ans)
        return {
            "answer": cached_ans,
            "sources": _format_sources(cached_src or []),
            "is_faithful": True,
        }

    expanded = resolve_and_expand(query, _memory)

    chunks = hybrid_search(expanded, top_k=8)
    if expanded.strip().lower() != query.strip().lower():
        raw_chunks = hybrid_search(query, top_k=8)
        seen_ids = {c.get("source_id") or f"{c.get('act')}_{c.get('section_number')}_{c.get('title')}" for c in chunks}
        for rc in raw_chunks:
            rid = rc.get("source_id") or f"{rc.get('act')}_{rc.get('section_number')}_{rc.get('title')}"
            if rid not in seen_ids:
                seen_ids.add(rid)
                chunks.append(rc)

    if not chunks:
        fallback = (
            "Your question is outside the scope of my legal knowledge base. "
            "Try asking about a specific act, section, or legal provision."
        )
        return {"answer": fallback, "sources": [], "is_faithful": True}

    if _is_multi_hop(expanded) or _is_multi_hop(query):
        seed_ids   = list({c["source_id"] for c in chunks})[:5]
        graph_hits = graph_expand(seed_ids, hops=1, max_nodes=8)
        existing   = {c["source_id"] for c in chunks}
        chunks    += [g for g in graph_hits if g["source_id"] not in existing]

    # Cap candidate chunks to ensure fast CPU reranking (<0.5s)
    chunks = chunks[:18]
    chunks = rerank(expanded or query, chunks, top_k=6)

    _memory.update_entities(chunks)

    _memory.add("user", query)
    answer = generate_answer(query, chunks, _memory.get_context_string(), expanded)
    _memory.add("assistant", answer)

    guard = check_faithfulness(answer, chunks)

    is_refusal = (
        "not available in my current knowledge base" in answer.lower()
        or "information is not available" in answer.lower()
    )
    if guard.get("is_faithful") and not is_refusal:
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
