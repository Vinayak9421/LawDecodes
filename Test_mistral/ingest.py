# from src.loader import load_json_docs
# from src.chunker import chunk_docs
# from src.embedder import build_and_save_index
# from src.config import KNOWLEDGE_BASE_DIR, VECTOR_STORE_PATH


# if __name__ == "__main__":
#     print("📂 Loading JSON docs...")
#     docs = load_json_docs("knowledge_base")
#     print(f"   → {len(docs)} documents loaded")
    
#     chunks = chunk_docs(docs)
#     print(f"   → {len(chunks)} chunks created")
    
#     build_and_save_index(chunks)


from src.loader    import load_json_docs
from src.chunker   import chunk_docs
from src.embedder  import build_and_save_index
from src.graph_rag import build_legal_graph

if __name__ == "__main__":
    print("📂 Loading JSON docs...")
    docs   = load_json_docs("knowledge_base")
    chunks = chunk_docs(docs)
    print(f"   → {len(chunks)} chunks created")
    build_and_save_index(chunks)
    build_legal_graph(chunks)
