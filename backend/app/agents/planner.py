from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from app.agents.state import ResearchState
from app.config import settings
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class PlannerAgent:
    """
    Planner Agent: Analyzes queries and creates research strategy
    
    Responsibilities:
    - Determine query complexity
    - Break complex queries into sub-questions
    - Identify information needs
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.primary_llm,
            api_key=settings.openai_api_key,
            temperature=0.2
        )
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a research planning assistant. Analyze the user's query and:

1. Determine its complexity (simple/moderate/complex):
   - Simple: Direct factual questions
   - Moderate: Comparison or multi-part questions
   - Complex: Research questions requiring synthesis from multiple sources

2. Break it down into 2-4 focused sub-questions if needed:
   - For simple queries: use the original query
   - For moderate/complex: create specific sub-questions

3. Be strategic and concise.

Format your response as:
Complexity: [simple/moderate/complex]
Sub-questions:
- [question 1]
- [question 2]
..."""),
            ("user", "Query: {query}")
        ])
    
    async def plan(self, state: ResearchState) -> Dict:
        """Plan the research approach"""
        
        try:
            response = await self.llm.ainvoke(
                self.prompt.format(query=state["query"])
            )
            
            content = response.content
            
            # Parse complexity
            complexity = "moderate"
            if "simple" in content.lower():
                complexity = "simple"
            elif "complex" in content.lower():
                complexity = "complex"
            
            # Extract sub-questions
            sub_questions = []
            for line in content.split('\n'):
                stripped = line.strip()
                if stripped.startswith(('-', '•', '1.', '2.', '3.', '4.')):
                    # Remove bullet points and numbering
                    question = stripped.lstrip('-•1234. ')
                    if question:
                        sub_questions.append(question)
            
            # Fallback to original query if no sub-questions found
            if not sub_questions:
                sub_questions = [state["query"]]
            
            logger.info(f"Planned {len(sub_questions)} sub-questions with complexity: {complexity}")
            
            return {
                "sub_questions": sub_questions,
                "complexity": complexity,
                "agent_trace": [{
                    "agent": "planner",
                    "action": "planned_research",
                    "output": {
                        "complexity": complexity,
                        "sub_questions": sub_questions,
                        "reasoning": content[:200]
                    }
                }]
            }
            
        except Exception as e:
            logger.error(f"Planner agent error: {e}")
            # Fallback to simple plan
            return {
                "sub_questions": [state["query"]],
                "complexity": "moderate",
                "agent_trace": [{
                    "agent": "planner",
                    "action": "fallback_plan",
                    "output": {"error": str(e)}
                }]
            }


# Global planner agent instance
planner_agent = PlannerAgent()
