import autogen
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
import os

from frameworks.base import DebateFramework
from api.schemas import FrameworkResult, AgentResult
from agents.prompts import (
    PRO_AGENT_PROMPT, 
    CON_AGENT_PROMPT, 
    FACT_CHECKER_AGENT_PROMPT, 
    JUDGE_AGENT_PROMPT
)
from core.config import settings

class AutoGenRunner(DebateFramework):
    def __init__(self):
        # AutoGen via Groq's OpenAI compatible endpoint
        self.config_list = [{
            "model": settings.DEFAULT_MODEL, 
            "api_key": settings.GROQ_API_KEY,
            "base_url": settings.GROQ_BASE_URL
        }]
        
    async def run_debate(self, topic: str) -> FrameworkResult:
        llm_config = {"config_list": self.config_list}
        
        # User Proxy to trigger the chat
        user_proxy = UserProxyAgent(
            name="User_Proxy",
            system_message="A human admin.",
            code_execution_config=False,
            human_input_mode="NEVER",
            llm_config=False # User proxy doesn't need to speak with LLM
        )
        
        pro_agent = AssistantAgent(
            name="Pro_Agent",
            system_message=PRO_AGENT_PROMPT.format(topic=topic),
            llm_config=llm_config
        )
        
        con_agent = AssistantAgent(
            name="Con_Agent",
            system_message=CON_AGENT_PROMPT.format(topic=topic),
            llm_config=llm_config
        )
        
        fact_checker = AssistantAgent(
            name="Fact_Checker",
            system_message=FACT_CHECKER_AGENT_PROMPT,
            llm_config=llm_config
        )
        
        judge = AssistantAgent(
            name="Judge",
            system_message=JUDGE_AGENT_PROMPT,
            llm_config=llm_config
        )
        
        # Force speaker order is hard in standard GroupChat without custom logic.
        # "round_robin" does next agent in list loop.
        # List: [Pro, Con, Fact, Judge]
        # Order: Pro -> Con -> Fact -> Judge -> Pro...
        # We want to LIMIT the round count.
        
        groupchat = GroupChat(
            agents=[pro_agent, con_agent, fact_checker, judge], 
            messages=[], 
            max_round=5, # 1: Pro, 2: Con, 3: Fact, 4: Judge, 5: Judge? or stop.
            speaker_selection_method="round_robin",
            allow_repeat_speaker=False
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config=llm_config)
        
        # Start chat
        # "Pro Agent, please start."
        # Because Pro is first in agents list, round_robin should pick it first if UserProxy doesn't count as "speaking" in the rotation?
        # Actually UserProxy initiates. Next is Pro.
        
        await user_proxy.a_initiate_chat(
            manager,
            message=f"Topic: {topic}. Pro Agent, state your case."
        )
        
        messages = groupchat.messages
        
        conversation = []
        for msg in messages:
            name = msg.get("name", "Unknown")
            content = msg.get("content", "")
            if name != "User_Proxy":
                conversation.append(AgentResult(agent_name=name, content=content))
                
        return FrameworkResult(framework="AutoGen", conversation=conversation)
