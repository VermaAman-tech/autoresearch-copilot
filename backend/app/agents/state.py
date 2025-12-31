from typing import TypedDict, List, Dict, Any, Annotated
from operator import add


class ResearchState(TypedDict):
    """
    State schema for the multi-agent research workflow
    
    The state flows through 5 agents:
    1. Planner: Analyzes query and creates sub-questions
    2. Retriever: Fetches relevant documents
    3. Reasoner: Synthesizes information
    4. Critic: Verifies claims and checks for hallucinations
    5. Final Answer: Formats response with citations
    """
    
    # Input
    query: str
    top_k: int
    confidence_threshold: float
    
    # Planning phase
    sub_questions: Annotated[List[str], add]
    complexity: str  # "simple" | "moderate" | "complex"
    
    # Retrieval phase
    retrieved_docs: Annotated[List[Dict], add]
    citations: Annotated[List[Dict], add]
    
    # Reasoning phase
    reasoning_steps: Annotated[List[Dict], add]
    synthesized_info: str
    
    # Verification phase
    confidence_scores: Dict[str, float]
    verified_claims: List[str]
    flagged_claims: List[str]
    
    # Output
    final_answer: str
    overall_confidence: float
    follow_up_questions: List[str]
    
    # Tracking
    agent_trace: Annotated[List[Dict[str, Any]], add]
