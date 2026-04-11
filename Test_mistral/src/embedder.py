# from sentence_transformers import SentenceTransformer
# from src.config import EMBEDDING_MODEL, VECTOR_STORE_PATH
# import faiss, pickle, numpy as np, os

# MODEL_NAME = "all-MiniLM-L6-v2"

# def get_embedder():
#     return SentenceTransformer(MODEL_NAME)

# def build_and_save_index(chunks: list[dict], store_path: str = "vector_store/faiss_index"):
#     os.makedirs(store_path, exist_ok=True)
#     embedder = get_embedder()
#     texts = [c["text"] for c in chunks]
#     print(f"⚙️  Embedding {len(texts)} chunks using {MODEL_NAME}...")
#     embeddings = embedder.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    
#     dim = embeddings.shape[1]
#     index = faiss.IndexFlatIP(dim)   # Inner Product = cosine sim (after normalization)
#     faiss.normalize_L2(embeddings)
#     index.add(embeddings)
    
#     faiss.write_index(index, f"{store_path}/index.faiss")
#     with open(f"{store_path}/index.pkl", "wb") as f:
#         pickle.dump(chunks, f)
#     print(f"✅ Index built with {index.ntotal} vectors saved to {store_path}")


from sentence_transformers import SentenceTransformer
import faiss, pickle, numpy as np, os
from src.config import EMBEDDING_MODEL, VECTOR_STORE_PATH

def get_embedder():
    return SentenceTransformer(EMBEDDING_MODEL)

def build_and_save_index(chunks: list[dict], store_path: str = VECTOR_STORE_PATH):
    os.makedirs(store_path, exist_ok=True)
    embedder = get_embedder()
    texts = [c["text"] for c in chunks]
    print(f"⚙️  Embedding {len(texts)} chunks using {EMBEDDING_MODEL}...")
    embeddings = embedder.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    faiss.write_index(index, f"{store_path}/index.faiss")
    with open(f"{store_path}/index.pkl", "wb") as f:
        pickle.dump(chunks, f)
    print(f"✅ Index built: {index.ntotal} vectors → {store_path}")
