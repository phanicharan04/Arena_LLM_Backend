import operator
from typing import Annotated, List, TypedDict, Union

from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from frameworks.base import DebateFramework
from api.schemas import FrameworkResult, AgentResult
from agents.prompts import (
    PRO_AGENT_PROMPT, 
    CON_AGENT_PROMPT, 
    FACT_CHECKER_AGENT_PROMPT, 
    JUDGE_AGENT_PROMPT
)
from core.config import settings

# Define the state of the graph
class DebateState(TypedDict):
    topic: str
    messages: Annotated[List[BaseMessage], operator.add]

class LangGraphRunner(DebateFramework):

    def __init__(self):
        if settings.GROQ_API_KEY:
            self.llm = ChatGroq(model_name=settings.DEFAULT_MODEL, api_key=settings.GROQ_API_KEY)
        else:
            raise ValueError("GROQ_API_KEY is required for Arena")
            
    def _create_node(self, system_prompt, name):
        async def node_func(state: DebateState):
            messages = state["messages"]
            topic = state["topic"]
            
            # Construct context
            # We want the agent to see the history
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt.format(topic=topic)),
                *messages
            ])
            
            chain = prompt | self.llm
            response = await chain.ainvoke({})
            
            # We explicitly label the message with the agent name for clarity in the output
            content_with_name = f"[{name}]: {response.content}"
            return {"messages": [AIMessage(content=content_with_name)]}
        return node_func

    async def run_debate(self, topic: str) -> FrameworkResult:
        workflow = StateGraph(DebateState)
        
        # Nodes
        workflow.add_node("pro_agent", self._create_node(PRO_AGENT_PROMPT, "Pro Agent"))
        workflow.add_node("con_agent", self._create_node(CON_AGENT_PROMPT, "Con Agent"))
        workflow.add_node("fact_checker", self._create_node(FACT_CHECKER_AGENT_PROMPT, "Fact Checker"))
        workflow.add_node("judge", self._create_node(JUDGE_AGENT_PROMPT, "Judge"))
        
        # Edges (Linear Flow: Pro -> Con -> Fact Checker -> Judge)
        workflow.set_entry_point("pro_agent")
        workflow.add_edge("pro_agent", "con_agent")
        workflow.add_edge("con_agent", "fact_checker")
        workflow.add_edge("fact_checker", "judge")
        workflow.add_edge("judge", END)
        
        app = workflow.compile()
        
        initial_state = {
            "topic": topic,
            "messages": []
        }
        
        final_state = await app.ainvoke(initial_state)
        
        # Parse messages to AgentResult
        conversation = []
        for msg in final_state["messages"]:
            if isinstance(msg, AIMessage):
                # Extract name if possible, or just dump content
                content = msg.content
                name = "Unknown"
                if content.startswith("["):
                    end_idx = content.find("]")
                    if end_idx != -1:
                        name = content[1:end_idx]
                        content = content[end_idx+2:].strip()
                
                conversation.append(AgentResult(agent_name=name, content=content))
                
        return FrameworkResult(framework="LangGraph", conversation=conversation)
