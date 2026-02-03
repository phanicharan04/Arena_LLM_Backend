"""
Meta-Evaluator for Framework Comparison

Hybrid scoring system:
- LLM evaluates: reasoning_quality, factual_accuracy, tool_usage
- Algorithm calculates: structure, consistency, latency
- Weighted formula computes: total score
"""

from typing import Dict
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel
from api.schemas import DebateVerdict, FrameworkResult, EvaluationScore
from evaluator.scorer import build_evaluation_score
from core.config import settings


class LLMScores(BaseModel):
    """Scores that the LLM evaluates (subjective metrics)"""
    framework: str
    reasoning_quality: float
    factual_accuracy: float
    tool_usage: float


class LLMEvaluation(BaseModel):
    """Complete LLM evaluation output"""
    winner: str
    explanation: str
    scores: list[LLMScores]


EVALUATION_PROMPT = """You are evaluating AI framework debate transcripts.

TASK: Rate each framework on SUBJECTIVE metrics only. The system will calculate objective metrics (structure, consistency, latency) automatically.

METRICS TO EVALUATE (0-10 scale):
1. reasoning_quality: How logical and deep are the arguments?
2. factual_accuracy: Are claims accurate and well-supported?
3. tool_usage: Did agents use any tools or cite sources?

FRAMEWORKS TO EVALUATE: {framework_names}

TRANSCRIPTS:
{transcripts}

RULES:
- The "winner" MUST be one of the framework names listed above
- Give honest scores - don't inflate
- Each score should be 0.0-10.0

Respond with the evaluation for ALL frameworks.
"""


class MetaEvaluator:
    def __init__(self):
        if settings.GROQ_API_KEY:
            self.llm = ChatGroq(
                model_name=settings.DEFAULT_MODEL, 
                temperature=0, 
                api_key=settings.GROQ_API_KEY
            )
        else:
            raise ValueError("GROQ_API_KEY required for Meta Evaluator")

    async def evaluate_debates(self, topic: str, results: Dict[str, FrameworkResult]) -> DebateVerdict:
        # Build transcript text
        transcript_text = ""
        framework_names = []
        for fw_name, result in results.items():
            framework_names.append(result.framework)
            transcript_text += f"\n=== {result.framework} ===\n"
            for agent_res in result.conversation:
                transcript_text += f"{agent_res.agent_name}: {agent_res.content}\n"
            transcript_text += "\n"
        
        # Get LLM evaluation for subjective metrics
        structured_llm = self.llm.with_structured_output(LLMEvaluation)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", EVALUATION_PROMPT),
            ("user", "Topic: {topic}")
        ])
        
        chain = prompt | structured_llm
        
        llm_eval = await chain.ainvoke({
            "topic": topic,
            "transcripts": transcript_text,
            "framework_names": ", ".join(framework_names)
        })
        
        # Collect all latencies for normalization
        all_latencies = [r.latency_ms for r in results.values()]
        
        # Build complete scores using hybrid approach
        final_scores: Dict[str, EvaluationScore] = {}
        
        for llm_score in llm_eval.scores:
            fw_key = None
            # Find matching result key
            for key, result in results.items():
                if result.framework == llm_score.framework or key == llm_score.framework.lower().replace(' ', '_'):
                    fw_key = key
                    break
            
            if fw_key and fw_key in results:
                final_scores[results[fw_key].framework] = build_evaluation_score(
                    reasoning_quality=llm_score.reasoning_quality,
                    factual_accuracy=llm_score.factual_accuracy,
                    tool_usage=llm_score.tool_usage,
                    result=results[fw_key],
                    all_latencies=all_latencies
                )
        
        # Determine winner by highest total score
        if final_scores:
            winner = max(final_scores.keys(), key=lambda k: final_scores[k].total)
        else:
            winner = llm_eval.winner
        
        return DebateVerdict(
            winner=winner,
            explanation=llm_eval.explanation,
            scores=final_scores
        )
