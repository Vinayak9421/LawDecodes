

from services.legal_guidance.src.loader    import load_json_docs
from services.legal_guidance.src.chunker   import chunk_docs
from services.legal_guidance.src.embedder  import build_and_save_index
from services.legal_guidance.src.graph_rag import build_legal_graph
from services.legal_guidance.src.config    import KNOWLEDGE_BASE_DIR

if __name__ == "__main__":
    print(f"📂 Loading JSON docs from '{KNOWLEDGE_BASE_DIR}'...")
    docs   = load_json_docs(KNOWLEDGE_BASE_DIR)
    chunks = chunk_docs(docs)
    print(f"   → {len(chunks)} chunks created")
    build_and_save_index(chunks)
    build_legal_graph(chunks)
