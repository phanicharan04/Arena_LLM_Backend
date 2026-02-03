from frameworks.base import DebateFramework
from api.schemas import FrameworkResult, AgentResult
from agents.prompts import (
    PRO_AGENT_PROMPT, 
    CON_AGENT_PROMPT, 
    FACT_CHECKER_AGENT_PROMPT, 
    JUDGE_AGENT_PROMPT
)
from core.config import settings

class SemanticKernelRunner(DebateFramework):
    """
    Semantic Kernel Runner using OpenAI-compatible client for Groq.
    This implementation simulates SK's multi-agent pattern using a raw async client
    for reliable Groq integration.
    """
    def __init__(self):
        pass

    async def _run_agent(self, system_prompt, history, topic):
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.GROQ_API_KEY, base_url=settings.GROQ_BASE_URL)
        
        msgs = [{"role": "system", "content": system_prompt.format(topic=topic)}]
        msgs.extend(history)
        
        res = await client.chat.completions.create(
            model=settings.DEFAULT_MODEL,
            messages=msgs
        )
        return res.choices[0].message.content

    async def run_debate(self, topic: str) -> FrameworkResult:
        conversation_result = []
        history = []
        
        # 1. Pro
        pro_resp = await self._run_agent(PRO_AGENT_PROMPT, history, topic)
        history.append({"role": "assistant", "content": f"[Pro]: {pro_resp}"})
        conversation_result.append(AgentResult(agent_name="Pro Agent", content=pro_resp))
        
        # 2. Con
        con_resp = await self._run_agent(CON_AGENT_PROMPT, history, topic)
        history.append({"role": "assistant", "content": f"[Con]: {con_resp}"})
        conversation_result.append(AgentResult(agent_name="Con Agent", content=con_resp))
        
        # 3. Fact Checker
        fc_resp = await self._run_agent(FACT_CHECKER_AGENT_PROMPT, history, topic)
        history.append({"role": "assistant", "content": f"[Fact Checker]: {fc_resp}"})
        conversation_result.append(AgentResult(agent_name="Fact Checker", content=fc_resp))
        
        # 4. Judge
        judge_resp = await self._run_agent(JUDGE_AGENT_PROMPT, history, topic)
        history.append({"role": "assistant", "content": f"[Judge]: {judge_resp}"})
        conversation_result.append(AgentResult(agent_name="Judge", content=judge_resp))
        
        return FrameworkResult(framework="Semantic Kernel", conversation=conversation_result)
