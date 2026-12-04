from sentence_transformers import CrossEncoder
from services.legal_guidance.src.config import RERANKER_MODEL, RERANK_TOP_K

_model = None

def get_reranker():
    global _model
    if _model is None:
        print("⚙️  Loading cross-encoder reranker...")
        _model = CrossEncoder(RERANKER_MODEL)
    return _model

def rerank(query: str, chunks: list[dict], top_k: int = RERANK_TOP_K) -> list[dict]:
    if not chunks:
        return chunks
    reranker = get_reranker()
    scores = reranker.predict([(query, c["text"]) for c in chunks])
    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = round(float(score), 4)
    ranked = sorted(chunks, key=lambda x: x["rerank_score"], reverse=True)
    return ranked[:top_k]
