from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core import QueryBundle
from typing import List, Dict, Any, Tuple
import logging

from app.rag.indexer import rag_indexer
from app.api.models import Citation

logger = logging.getLogger(__name__)


class RAGRetriever:
    """
    Retriever for RAG pipeline using vector similarity search
    
    Features:
    - Vector similarity search
    - Configurable top-k
    - Confidence threshold filtering
    - Citation generation
    """
    
    def __init__(self):
        self.index = rag_indexer.get_index()
    
    async def retrieve(
        self, 
        query: str, 
        top_k: int = 5,
        confidence_threshold: float = 0.7
    ) -> Tuple[List[Dict], List[Citation]]:
        """
        Retrieve relevant documents and generate citations
        
        Args:
            query: Search query
            top_k: Number of top documents to retrieve
            confidence_threshold: Minimum relevance score (0.0-1.0)
            
        Returns:
            Tuple of (documents, citations)
        """
        try:
            # Create retriever
            retriever = VectorIndexRetriever(
                index=self.index,
                similarity_top_k=top_k,
            )
            
            # Retrieve nodes
            nodes = retriever.retrieve(query)
            
            # Convert to documents and citations
            documents = []
            citations = []
            
            for node in nodes:
                # Get similarity score (FAISS returns L2 distance, lower is better)
                # Convert to similarity score (0-1 range, higher is better)
                score = node.score if hasattr(node, 'score') else 1.0
                
                # Normalize score to 0-1 range (simple heuristic)
                # For L2 distance, we invert and normalize
                normalized_score = max(0.0, min(1.0, 1.0 / (1.0 + score)))
                
                if normalized_score >= confidence_threshold:
                    # Extract document data
                    doc_data = {
                        "text": node.node.text,
                        "metadata": node.node.metadata,
                        "score": normalized_score
                    }
                    documents.append(doc_data)
                    
                    # Create citation
                    citation = Citation(
                        document=node.node.metadata.get("source", "Unknown"),
                        page=node.node.metadata.get("page"),
                        section=node.node.metadata.get("section"),
                        relevance_score=normalized_score,
                        excerpt=node.node.text[:200] + "..." if len(node.node.text) > 200 else node.node.text
                    )
                    citations.append(citation)
            
            logger.info(f"Retrieved {len(documents)} relevant documents for query: {query[:50]}...")
            return documents, citations
            
        except Exception as e:
            logger.error(f"Error during retrieval: {e}")
            # Return empty results instead of crashing
            return [], []


# Global RAG retriever instance
rag_retriever = RAGRetriever()
