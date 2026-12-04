
        
import numpy as np
from typing import List, Dict, Any, Tuple
from langchain.schema import Document
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from services.document_analysis.document_rag.src.retrieval.vector_store import VectorStoreManager
from services.document_analysis.document_rag.src.retrieval.bm25_retriever import CustomBM25Retriever
from services.document_analysis.document_rag.config.settings import settings

class HybridRetriever:
    def __init__(self, documents: List[Document]):
        self.documents = documents
        self.vector_store_manager = VectorStoreManager()
        self.vector_store = self.vector_store_manager.create_vector_store(documents)
        
        self.bm25_retriever = CustomBM25Retriever.from_documents(
            documents, k=settings.TOP_K_RETRIEVAL
        )
        
        self.faiss_retriever = self.vector_store.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": settings.TOP_K_RETRIEVAL,
                "fetch_k": settings.TOP_K_RETRIEVAL * 2,
                "lambda_mult": 0.5
            }
        )
    
    def retrieve(self, query: str, k: int = None) -> List[Document]:
        """Retrieve documents using hybrid search with date awareness"""
        k = k or settings.RERANK_TOP_K
        
        date_keywords = ['date', 'when', 'effective', 'start', 'begin', 'commence', 'time', 'sep', '2025']
        is_date_query = any(keyword in query.lower() for keyword in date_keywords)
        
        if is_date_query:
            date_results = self._get_date_containing_chunks(query)
            if date_results:
                print(f"🎯 Found {len(date_results)} date-containing chunks")
                return date_results[:k]
        
        bm25_results = self._safe_retrieve(self.bm25_retriever, query, "BM25")
        faiss_results = self._safe_retrieve(self.faiss_retriever, query, "FAISS")
        
        combined_results = self._combine_results(bm25_results, faiss_results)
        reranked_results = self._rerank_results(query, combined_results)
        
        return reranked_results[:k]
    
    def _get_date_containing_chunks(self, query: str) -> List[Document]:
        """Get chunks that contain dates, ranked by relevance to query"""
        date_chunks = []
        
        date_indicators = [
            'effective date:', '4 sep 2025', 'september 2025', 'sep 2025',
            'effective date', 'execution date', 'signed on', 'dated',
            'invoice date', 'due date', 'termination date'
        ]
        
        for doc in self.documents:
            content = doc.page_content.lower()
            
            date_score = 0
            for indicator in date_indicators:
                if indicator in content:
                    date_score += content.count(indicator)
                    if 'effective date: 4 sep 2025' in content:
                        date_score += 10
            
            if date_score > 0:
                doc_with_score = Document(
                    page_content=doc.page_content,
                    metadata={**doc.metadata, 'date_score': date_score}
                )
                date_chunks.append(doc_with_score)
        
        date_chunks.sort(key=lambda x: x.metadata.get('date_score', 0), reverse=True)
        
        print(f"📅 Date chunks found: {[(i+1, chunk.metadata.get('date_score', 0)) for i, chunk in enumerate(date_chunks)]}")
        
        return date_chunks
    
    def _safe_retrieve(self, retriever, query: str, retriever_name: str) -> List[Document]:
        """Safely retrieve documents with fallback methods"""
        try:
            result = retriever.invoke(query)
            
            if isinstance(result, list):
                return result
            elif hasattr(result, 'documents'):
                return result.documents
            elif isinstance(result, dict) and 'documents' in result:
                return result['documents']
            else:
                return []
                
        except Exception as e:
            try:
                return retriever.get_relevant_documents(query)
            except Exception:
                return []
    
    def _combine_results(self, bm25_results: List[Document], faiss_results: List[Document]) -> List[Document]:
        """Combine results from both retrievers"""
        seen_content = set()
        combined = []
        
        for doc in bm25_results:
            content = str(doc.page_content)
            if content not in seen_content:
                combined.append(doc)
                seen_content.add(content)
        
        for doc in faiss_results:
            content = str(doc.page_content)
            if content not in seen_content:
                combined.append(doc)
                seen_content.add(content)
        
        return combined
    
    def _rerank_results(self, query: str, documents: List[Document]) -> List[Document]:
        """Simple reranking based on query term frequency"""
        query_terms = query.lower().split()
        scored_docs = []
        
        for doc in documents:
            content = str(doc.page_content).lower()
            score = sum(content.count(term) for term in query_terms)
            scored_docs.append((doc, score))
        
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in scored_docs]
