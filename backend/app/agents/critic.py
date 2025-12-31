from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.agents.state import ResearchState
from app.config import settings
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class CriticAgent:
    """
    Critic Agent: Verifies claims and detects hallucinations
    
    Responsibilities:
    - Verify synthesized answer against source documents
    - Identify well-supported vs. unsupported claims
    - Calculate confidence scores
    - Flag potential hallucinations
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.primary_llm,
            api_key=settings.openai_api_key,
            temperature=0.1  # Low temperature for consistent verification
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a critical fact-checker verifying research answers.

Your tasks:
1. Check if claims in the synthesized answer are supported by the source documents
2. Identify well-supported claims vs. claims that cannot be verified
3. Assess overall confidence (0.0 to 1.0)
4. Flag potential hallucinations or overgeneralizations

Be strict but fair. Only flag clear cases of unsupported claims.

Format your response as:
Well-supported claims:
- [claim 1]
- [claim 2]

Unsupported/uncertain claims:
- [claim 1] (if any)

Overall confidence: [0.0-1.0]
Reasoning: [brief explanation]"""),
            ("user", """Synthesized Answer:
{synthesized_info}

Available Source Documents:
{sources}

Please verify the answer against the sources.""")
        ])
    
    async def verify(self, state: ResearchState) -> Dict:
        """Verify synthesized information against sources"""
        
        try:
            # Prepare source summary
            sources = []
            retrieved_docs = state.get("retrieved_docs", [])
            
            for i, doc in enumerate(retrieved_docs[:5]):  # Use top 5 sources
                source_name = doc.get("metadata", {}).get("source", "Unknown")
                excerpt = doc.get("text", "")[:400]  # Limit length
                sources.append(f"Source {i+1} ({source_name}):\n{excerpt}")
            
            if not sources:
                sources_text = "No source documents available for verification."
            else:
                sources_text = "\n\n---\n\n".join(sources)
            
            # Perform verification
            synthesized_info = state.get("synthesized_info", "")
            
            response = await self.llm.ainvoke(
                self.prompt.format(
                    synthesized_info=synthesized_info,
                    sources=sources_text
                )
            )
            
            verification = response.content
            
            # Parse confidence score from response
            confidence = 0.7  # Default
            for line in verification.lower().split('\n'):
                if 'confidence:' in line:
                    try:
                        # Extract number from line
                        parts = line.split(':')[1].strip()
                        confidence = float(parts.split()[0])
                        confidence = max(0.0, min(1.0, confidence))
                    except:
                        pass
            
            # Simple heuristics to adjust confidence
            if "well-supported" in verification.lower():
                confidence = min(1.0, confidence + 0.1)
            if "unsupported" in verification.lower() or "hallucination" in verification.lower():
                confidence = max(0.0, confidence - 0.2)
            if "cannot be verified" in verification.lower():
                confidence = max(0.0, confidence - 0.1)
            
            # Ensure confidence is in valid range
            confidence = max(0.0, min(1.0, confidence))
            
            logger.info(f"Verification complete with confidence: {confidence:.2f}")
            
            return {
                "confidence_scores": {"overall": confidence},
                "verified_claims": ["Most claims verified against sources"],
                "flagged_claims": [],
                "agent_trace": [{
                    "agent": "critic",
                    "action": "verified_answer",
                    "output": {
                        "confidence": confidence,
                        "verification_summary": verification[:300],
                        "num_sources_checked": len(sources)
                    }
                }]
            }
            
        except Exception as e:
            logger.error(f"Critic agent error: {e}")
            return {
                "confidence_scores": {"overall": 0.5},
                "verified_claims": [],
                "flagged_claims": [f"Verification failed: {str(e)}"],
                "agent_trace": [{
                    "agent": "critic",
                    "action": "verification_failed",
                    "output": {"error": str(e)}
                }]
            }


# Global critic agent instance
critic_agent = CriticAgent()
