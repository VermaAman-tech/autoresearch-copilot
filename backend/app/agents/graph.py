from langgraph.graph import StateGraph, END
from app.agents.state import ResearchState
from app.agents.planner import planner_agent
from app.agents.retriever import retriever_agent
from app.agents.reasoner import reasoning_agent
from app.agents.critic import critic_agent
from app.agents.final_answer import final_answer_agent
import logging

logger = logging.getLogger(__name__)


# Define the workflow graph
workflow = StateGraph(ResearchState)

# Add agent nodes
workflow.add_node("planner", planner_agent.plan)
workflow.add_node("retriever", retriever_agent.retrieve)
workflow.add_node("reasoner", reasoning_agent.reason)
workflow.add_node("critic", critic_agent.verify)
workflow.add_node("final", final_answer_agent.finalize)

# Define the flow:
# Start -> Planner -> Retriever -> Reasoner -> Critic -> Final -> End
workflow.set_entry_point("planner")
workflow.add_edge("planner", "retriever")
workflow.add_edge("retriever", "reasoner")
workflow.add_edge("reasoner", "critic")
workflow.add_edge("critic", "final")
workflow.add_edge("final", END)

# Compile the graph
research_graph = workflow.compile()

logger.info("✓ Research workflow graph compiled successfully")
logger.info("  Workflow: Planner → Retriever → Reasoner → Critic → Final Answer")
