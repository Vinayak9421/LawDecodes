# from rank_bm25 import BM25Okapi
# from sentence_transformers import SentenceTransformer
# import faiss, pickle, numpy as np
# from src.config import EMBEDDING_MODEL, VECTOR_STORE_PATH, TOP_K

# def load_index(store_path: str = VECTOR_STORE_PATH):
#     index = faiss.read_index(f"{store_path}/index.faiss")
#     with open(f"{store_path}/index.pkl", "rb") as f:
#         chunks = pickle.load(f)
#     return index, chunks

# def hybrid_search(query: str, top_k: int = TOP_K, min_semantic_score: float = 0.35):
#     index, chunks = load_index()
#     embedder = SentenceTransformer(EMBEDDING_MODEL)

#     # --- Semantic Search (FAISS) ---
#     q_embed = embedder.encode([query], convert_to_numpy=True)
#     faiss.normalize_L2(q_embed)
#     distances, indices = index.search(q_embed, top_k * 2)

#     semantic_scores = {}
#     for rank, (idx, score) in enumerate(zip(indices[0], distances[0])):
#         if idx != -1:
#             semantic_scores[idx] = {"score": float(score), "rank": rank}

#     # --- Keyword Search (BM25) ---
#     tokenized_corpus = [c["text"].lower().split() for c in chunks]
#     bm25 = BM25Okapi(tokenized_corpus)
#     bm25_scores = bm25.get_scores(query.lower().split())
#     top_bm25_idx = np.argsort(bm25_scores)[::-1][:top_k * 2]

#     keyword_scores = {int(i): {"score": float(bm25_scores[i]), "rank": r}
#                       for r, i in enumerate(top_bm25_idx)}

#     # --- Reciprocal Rank Fusion ---
#     fused = {}
#     k = 60
#     all_ids = set(semantic_scores.keys()) | set(keyword_scores.keys())
#     for idx in all_ids:
#         sem_rank = semantic_scores.get(idx, {}).get("rank", top_k * 2)
#         kw_rank  = keyword_scores.get(idx, {}).get("rank", top_k * 2)
#         fused[idx] = (1 / (k + sem_rank)) + (1 / (k + kw_rank))

#     top_ids = sorted(fused, key=lambda x: fused[x], reverse=True)[:top_k]

#     results = []
#     for idx in top_ids:
#         sem_score = semantic_scores.get(idx, {}).get("score", 0.0)
#         # ✅ Filter out low-confidence chunks
#         if sem_score < min_semantic_score:
#             continue
#         chunk = chunks[idx].copy()
#         chunk["semantic_score"] = round(sem_score, 4)
#         chunk["keyword_score"]  = round(keyword_scores.get(idx, {}).get("score", 0.0), 4)
#         chunk["fusion_score"]   = round(fused[idx], 6)
#         results.append(chunk)

#     return results



from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
import faiss, pickle, numpy as np
from src.config import EMBEDDING_MODEL, VECTOR_STORE_PATH, TOP_K, MIN_SEMANTIC_SCORE

def load_index(store_path: str = VECTOR_STORE_PATH):
    index = faiss.read_index(f"{store_path}/index.faiss")
    with open(f"{store_path}/index.pkl", "rb") as f:
        chunks = pickle.load(f)
    return index, chunks

def hybrid_search(query: str, top_k: int = TOP_K, min_score: float = MIN_SEMANTIC_SCORE) -> list[dict]:
    index, chunks = load_index()
    embedder = SentenceTransformer(EMBEDDING_MODEL)

    # Semantic (FAISS)
    q_embed = embedder.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(q_embed)
    distances, indices = index.search(q_embed, top_k * 2)
    semantic_scores = {
        int(idx): {"score": float(score), "rank": rank}
        for rank, (idx, score) in enumerate(zip(indices[0], distances[0]))
        if idx != -1
    }

    # Keyword (BM25)
    bm25 = BM25Okapi([c["text"].lower().split() for c in chunks])
    bm25_raw = bm25.get_scores(query.lower().split())
    top_bm25 = np.argsort(bm25_raw)[::-1][:top_k * 2]
    keyword_scores = {
        int(i): {"score": float(bm25_raw[i]), "rank": r}
        for r, i in enumerate(top_bm25)
    }

    # Reciprocal Rank Fusion
    k = 60
    fused = {}
    for idx in set(semantic_scores) | set(keyword_scores):
        s_rank = semantic_scores.get(idx, {}).get("rank", top_k * 2)
        k_rank = keyword_scores.get(idx, {}).get("rank", top_k * 2)
        fused[idx] = (1 / (k + s_rank)) + (1 / (k + k_rank))

    results = []
    for idx in sorted(fused, key=lambda x: fused[x], reverse=True)[:top_k]:
        sem = semantic_scores.get(idx, {}).get("score", 0.0)
        if sem < min_score:
            continue
        chunk = chunks[idx].copy()
        chunk["semantic_score"] = round(sem, 4)
        chunk["keyword_score"]  = round(keyword_scores.get(idx, {}).get("score", 0.0), 4)
        chunk["fusion_score"]   = round(fused[idx], 6)
        chunk["retrieval_type"] = "hybrid"
        results.append(chunk)
    return results
