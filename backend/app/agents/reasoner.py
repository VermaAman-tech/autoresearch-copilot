from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.agents.state import ResearchState
from app.config import settings
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class ReasoningAgent:
    """
    Reasoning Agent: Synthesizes information from retrieved documents
    
    Responsibilities:
    - Combine information from multiple sources
    - Compare and contrast viewpoints
    - Identify patterns and insights
    - Note uncertainties and gaps
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.primary_llm,
            api_key=settings.openai_api_key,
            temperature=0.3
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a research analyst synthesizing information to answer queries.

Your tasks:
1. Combine information from all provided sources
2. Compare and contrast different viewpoints if they exist
3. Identify key patterns and insights
4. Note any uncertainties or information gaps
5. Provide a comprehensive, structured synthesis

Be thorough but concise. Focus on answering the query directly."""),
            ("user", """Query: {query}

Retrieved Information from Sources:
{context}

Please provide a detailed synthesis that addresses the query.""")
        ])
    
    async def reason(self, state: ResearchState) -> Dict:
        """Synthesize information from retrieved documents"""
        
        try:
            # Prepare context from retrieved documents
            context_parts = []
            retrieved_docs = state.get("retrieved_docs", [])
            
            # Limit to top 10 documents to avoid context overflow
            for i, doc in enumerate(retrieved_docs[:10]):
                source = doc.get("metadata", {}).get("source", "Unknown")
                page = doc.get("metadata", {}).get("page", "")
                score = doc.get("score", 0.0)
                
                page_info = f" (page {page})" if page else ""
                context_parts.append(
                    f"[Source {i+1}: {source}{page_info} - Relevance: {score:.2f}]\n{doc['text']}\n"
                )
            
            if not context_parts:
                # No documents retrieved
                context = "No relevant documents found in the knowledge base."
            else:
                context = "\n---\n".join(context_parts)
            
            # Generate synthesis
            response = await self.llm.ainvoke(
                self.prompt.format(
                    query=state["query"],
                    context=context
                )
            )
            
            synthesized = response.content
            
            logger.info(f"Completed reasoning synthesis ({len(synthesized)} chars)")
            
            return {
                "synthesized_info": synthesized,
                "reasoning_steps": [{
                    "step": "synthesis",
                    "output": synthesized[:300] + "..." if len(synthesized) > 300 else synthesized,
                    "num_sources_used": len(context_parts)
                }],
                "agent_trace": [{
                    "agent": "reasoner",
                    "action": "synthesized_information",
                    "output": {
                        "length": len(synthesized),
                        "num_sources": len(context_parts)
                    }
                }]
            }
            
        except Exception as e:
            logger.error(f"Reasoning agent error: {e}")
            return {
                "synthesized_info": f"Unable to synthesize answer due to error: {str(e)}",
                "reasoning_steps": [],
                "agent_trace": [{
                    "agent": "reasoner",
                    "action": "synthesis_failed",
                    "output": {"error": str(e)}
                }]
            }


# Global reasoning agent instance
reasoning_agent = ReasoningAgent()
