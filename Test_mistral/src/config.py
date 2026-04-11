# from dotenv import load_dotenv
# import os

# load_dotenv()

# # Ollama
# OLLAMA_HOST       = os.getenv("OLLAMA_HOST", "http://localhost:11434")
# OLLAMA_MODEL      = os.getenv("OLLAMA_MODEL", "mistral")

# # Embeddings
# EMBEDDING_MODEL   = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# # Chunking
# CHUNK_SIZE        = int(os.getenv("CHUNK_SIZE", 300))
# CHUNK_OVERLAP     = int(os.getenv("CHUNK_OVERLAP", 50))

# # Retrieval
# TOP_K             = int(os.getenv("TOP_K", 5))

# # Paths
# KNOWLEDGE_BASE_DIR = os.getenv("KNOWLEDGE_BASE_DIR", "knowledge_base")
# VECTOR_STORE_PATH  = os.getenv("VECTOR_STORE_PATH", "vector_store/faiss_index")

# # Memory
# MAX_MEMORY_TURNS  = int(os.getenv("MAX_MEMORY_TURNS", 6))


from dotenv import load_dotenv
import os

load_dotenv()

OLLAMA_HOST                = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL               = os.getenv("OLLAMA_MODEL", "mistral")
EMBEDDING_MODEL            = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
RERANKER_MODEL             = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
CHUNK_SIZE                 = int(os.getenv("CHUNK_SIZE", 300))
CHUNK_OVERLAP              = int(os.getenv("CHUNK_OVERLAP", 50))
TOP_K                      = int(os.getenv("TOP_K", 8))
RERANK_TOP_K               = int(os.getenv("RERANK_TOP_K", 4))
MIN_SEMANTIC_SCORE         = float(os.getenv("MIN_SEMANTIC_SCORE", 0.30))
KNOWLEDGE_BASE_DIR         = os.getenv("KNOWLEDGE_BASE_DIR", "knowledge_base")
VECTOR_STORE_PATH          = os.getenv("VECTOR_STORE_PATH", "vector_store/faiss_index")
MAX_MEMORY_TURNS           = int(os.getenv("MAX_MEMORY_TURNS", 8))
CACHE_SIMILARITY_THRESHOLD = float(os.getenv("CACHE_SIMILARITY_THRESHOLD", 0.92))
CACHE_TTL_DAYS             = int(os.getenv("CACHE_TTL_DAYS", 30))
