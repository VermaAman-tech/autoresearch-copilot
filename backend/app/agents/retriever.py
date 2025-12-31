from app.agents.state import ResearchState
from app.rag.retriever import rag_retriever
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class RetrieverAgent:
    """
    Retriever Agent: Fetches relevant documents from vector store
    
    Responsibilities:
    - Retrieve documents for each sub-question
    - Rank and filter by relevance
    - Generate citations
    """
    
    async def retrieve(self, state: ResearchState) -> Dict:
        """Retrieve relevant documents for all sub-questions"""
        
        try:
            all_docs = []
            all_citations = []
            
            # Get sub-questions from state
            sub_questions = state.get("sub_questions", [state["query"]])
            
            # Retrieve for each sub-question
            for sub_q in sub_questions:
                logger.info(f"Retrieving documents for: {sub_q[:50]}...")
                
                docs, citations = await rag_retriever.retrieve(
                    query=sub_q,
                    top_k=state.get("top_k", 5),
                    confidence_threshold=state.get("confidence_threshold", 0.7)
                )
                
                all_docs.extend(docs)
                all_citations.extend([c.dict() for c in citations])
            
            # Remove duplicates (by document source + page)
            seen = set()
            unique_docs = []
            unique_citations = []
            
            for doc, citation in zip(all_docs, all_citations):
                key = (citation.get('document', ''), citation.get('page', 0))
                if key not in seen:
                    seen.add(key)
                    unique_docs.append(doc)
                    unique_citations.append(citation)
            
            logger.info(f"Retrieved {len(unique_docs)} unique documents from {len(sub_questions)} sub-questions")
            
            return {
                "retrieved_docs": unique_docs,
                "citations": unique_citations,
                "agent_trace": [{
                    "agent": "retriever",
                    "action": "retrieved_documents",
                    "output": {
                        "num_documents": len(unique_docs),
                        "num_citations": len(unique_citations),
                        "num_queries": len(sub_questions)
                    }
                }]
            }
            
        except Exception as e:
            logger.error(f"Retriever agent error: {e}")
            return {
                "retrieved_docs": [],
                "citations": [],
                "agent_trace": [{
                    "agent": "retriever",
                    "action": "retrieval_failed",
                    "output": {"error": str(e)}
                }]
            }


# Global retriever agent instance
retriever_agent = RetrieverAgent()
