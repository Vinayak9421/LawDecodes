import pickle, time, numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from services.legal_guidance.src.config import EMBEDDING_MODEL, CACHE_SIMILARITY_THRESHOLD, CACHE_TTL_DAYS

_THIS_DIR = Path(__file__).resolve().parent
CACHE_FILE = str(_THIS_DIR.parent / "vector_store" / "semantic_cache.pkl")

class SemanticCache:
    def __init__(self):
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)
        self.store    = self._load()

    def _load(self):
        if Path(CACHE_FILE).exists():
            with open(CACHE_FILE, "rb") as f:
                return pickle.load(f)
        return []

    def _save(self):
        Path(CACHE_FILE).parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE_FILE, "wb") as f:
            pickle.dump(self.store, f)

    def _cosine(self, a, b):
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10))

    def lookup(self, query: str):
        if not self.store:
            return None, None, 0.0
        q_vec = self.embedder.encode(query, normalize_embeddings=True)
        best, best_score = None, 0.0
        for entry in self.store:
            if (time.time() - entry["timestamp"]) / 86400 > CACHE_TTL_DAYS:
                continue
            score = self._cosine(q_vec, entry["embedding"])
            if score > best_score:
                best_score, best = score, entry
        if best and best_score >= CACHE_SIMILARITY_THRESHOLD:
            best["hits"] += 1
            self._save()
            return best["answer"], best["sources"], round(best_score, 4)
        return None, None, 0.0

    def save_entry(self, query: str, answer: str, sources: list):
        q_vec = self.embedder.encode(query, normalize_embeddings=True)
        self.store.append({
            "embedding": q_vec, "query": query,
            "answer": answer,   "sources": sources,
            "hits": 0,          "timestamp": time.time()
        })
        self._save()

    def stats(self) -> dict:
        top = sorted(self.store, key=lambda x: x["hits"], reverse=True)[:5]
        return {
            "total_cached": len(self.store),
            "total_hits":   sum(e["hits"] for e in self.store),
            "top_queries":  [(t["query"][:60], t["hits"]) for t in top]
        }
