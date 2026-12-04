

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    LLM_MODEL = "gemini-2.5-flash"
    EMBEDDING_DIMENSION = 384
    
    CHUNK_SIZE = 800
    CHUNK_OVERLAP = 200
    TOP_K_RETRIEVAL = 10
    RERANK_TOP_K = 5
    
    BM25_WEIGHT = 0.6
    SEMANTIC_WEIGHT = 0.4
    
    MAX_MEMORY_TOKENS = 2000
    MEMORY_SUMMARY_THRESHOLD = 1500
    
    DATA_PATH = "data/"
    RAW_DATA_PATH = "data/raw/"
    PROCESSED_DATA_PATH = "data/processed/"
    VECTOR_STORE_PATH = "data/vector_stores/"
    CACHE_PATH = "cache/"
    LOGS_PATH = "logs/"
    
    MIN_CITATION_SCORE = 0.5
    MAX_SOURCES_PER_RESPONSE = 3

settings = Settings()
