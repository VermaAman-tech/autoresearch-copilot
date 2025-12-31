from fastapi import APIRouter, HTTPException
from app.api.models import QueryRequest, QueryResponse
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/query", response_model=QueryResponse)
async def research_query(request: QueryRequest):
    """
    Execute research query through multi-agent RAG workflow
    
    This endpoint orchestrates the entire research pipeline:
    1. Planning: Breaks down the query
    2. Retrieval: Gets relevant documents from vector store
    3. Reasoning: Synthesizes information
    4. Verification: Checks for hallucinations
    5. Final Answer: Formats response with citations
    """
    try:
        # Import here to avoid circular dependencies
        from app.agents.graph import research_graph
        from app.agents.state import ResearchState
        
        # Initialize state
        initial_state: ResearchState = {
            "query": request.query,
            "top_k": request.top_k,
            "confidence_threshold": request.confidence_threshold,
            "sub_questions": [],
            "complexity": "moderate",
            "retrieved_docs": [],
            "citations": [],
            "reasoning_steps": [],
            "synthesized_info": "",
            "confidence_scores": {},
            "verified_claims": [],
            "flagged_claims": [],
            "final_answer": "",
            "overall_confidence": 0.7,
            "follow_up_questions": [],
            "agent_trace": []
        }
        
        # Execute workflow
        logger.info(f"Executing research workflow for query: {request.query}")
        final_state = await research_graph.ainvoke(initial_state)
        
        # Convert citations
        from app.api.models import Citation
        citations = [Citation(**c) for c in final_state.get("citations", [])]
        
        # Build response
        response = QueryResponse(
            answer=final_state.get("final_answer", "No answer generated"),
            citations=citations,
            confidence=final_state.get("overall_confidence", 0.0),
            reasoning_trace=final_state.get("agent_trace", []),
            follow_up_questions=final_state.get("follow_up_questions", []),
            metadata={
                "complexity": final_state.get("complexity", "unknown"),
                "sub_questions": final_state.get("sub_questions", []),
                "num_sources": len(final_state.get("retrieved_docs", []))
            }
        )
        
        logger.info("Research query completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
