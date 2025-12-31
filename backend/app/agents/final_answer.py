from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.agents.state import ResearchState
from app.config import settings
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class FinalAnswerAgent:
    """
    Final Answer Agent: Formats response and generates follow-ups
    
    Responsibilities:
    - Format synthesized answer clearly
    - Generate relevant follow-up questions
    - Add metadata and polish presentation
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.primary_llm,
            api_key=settings.openai_api_key,
            temperature=0.3
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a research assistant providing final formatted answers.

Your tasks:
1. Present the synthesized answer in a clear, professional format
2. Generate 3-4 relevant follow-up questions that:
   - Dive deeper into specific aspects
   - Explore related topics
   - Address potential next steps
3. Use accessible language while maintaining accuracy

Format your response as:
[Present the answer in a clear, structured way]

Follow-up questions:
- [Question 1]
- [Question 2]
- [Question 3]
- [Question 4]"""),
            ("user", """Original Query: {query}

Synthesized Information:
{synthesized_info}

Please provide the final formatted answer with follow-up questions.""")
        ])
    
    async def finalize(self, state: ResearchState) -> Dict:
        """Create final formatted answer with follow-up questions"""
        
        try:
            synthesized_info = state.get("synthesized_info", "")
            
            if not synthesized_info or synthesized_info.startswith("Unable to"):
                # No valid synthesis available
                return {
                    "final_answer": "I apologize, but I don't have enough information in my knowledge base to answer this question comprehensively. Please try uploading relevant documents or rephrasing your query.",
                    "follow_up_questions": [
                        "Could you provide more context about what you're looking for?",
                        "Would you like to upload relevant documents to help answer this question?"
                    ],
                    "overall_confidence": 0.0,
                    "agent_trace": [{
                        "agent": "final_answer",
                        "action": "insufficient_information",
                        "output": {}
                    }]
                }
            
            response = await self.llm.ainvoke(
                self.prompt.format(
                    query=state["query"],
                    synthesized_info=synthesized_info
                )
            )
            
            content = response.content
            
            # Extract follow-up questions
            follow_ups = []
            lines = content.split('\n')
            in_followup_section = False
            
            for line in lines:
                if 'follow-up' in line.lower() or 'follow up' in line.lower():
                    in_followup_section = True
                    continue
                
                if in_followup_section:
                    stripped = line.strip()
                    if stripped.startswith(('-', '•', '1.', '2.', '3.', '4.')) and '?' in stripped:
                        # Clean up the question
                        question = stripped.lstrip('-•1234. ').strip()
                        if len(question) < 200:  # Reasonable question length
                            follow_ups.append(question)
            
            # Limit to 4 follow-up questions
            follow_ups = follow_ups[:4]
            
            # If no follow-ups found, generate generic ones
            if not follow_ups:
                follow_ups = [
                    "Can you provide more details about this topic?",
                    "What are the practical applications of this?",
                    "Are there any limitations or challenges to consider?"
                ]
            
            # Get confidence score from state
            overall_confidence = state.get("confidence_scores", {}).get("overall", 0.7)
            
            logger.info(f"Generated final answer with {len(follow_ups)} follow-up questions")
            
            return {
                "final_answer": content,
                "follow_up_questions": follow_ups,
                "overall_confidence": overall_confidence,
                "agent_trace": [{
                    "agent": "final_answer",
                    "action": "formatted_response",
                    "output": {
                        "answer_length": len(content),
                        "num_followups": len(follow_ups)
                    }
                }]
            }
            
        except Exception as e:
            logger.error(f"Final answer agent error: {e}")
            return {
                "final_answer": state.get("synthesized_info", "Error generating final answer."),
                "follow_up_questions": [],
                "overall_confidence": 0.5,
                "agent_trace": [{
                    "agent": "final_answer",
                    "action": "formatting_failed",
                    "output": {"error": str(e)}
                }]
            }


# Global final answer agent instance
final_answer_agent = FinalAnswerAgent()
