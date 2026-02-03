from pydantic import BaseModel
from typing import Dict, List, Any, Optional

class DebateRequest(BaseModel):
    topic: str
    frameworks: List[str] = ["langgraph", "autogen", "semantic_kernel"]

class AgentResult(BaseModel):
    agent_name: str
    content: str
    
class FrameworkResult(BaseModel):
    framework: str
    conversation: List[AgentResult]
    latency_ms: float = 0.0  # Execution time in milliseconds
    
class EvaluationScore(BaseModel):
    reasoning_quality: float  # LLM-evaluated (0-10)
    factual_accuracy: float   # LLM-evaluated (0-10)
    structure: float          # Algorithmic: format adherence (0-10)
    tool_usage: float         # LLM-evaluated (0-10)
    consistency: float        # Algorithmic: all agents responded (0-10)
    latency: float            # Algorithmic: normalized latency score (0-10)
    total: float              # Weighted average
    
class DebateVerdict(BaseModel):
    winner: str
    explanation: str
    scores: Dict[str, EvaluationScore]
    
class DebateResponse(DebateVerdict):
    results: Dict[str, FrameworkResult]
