from fastapi import APIRouter, HTTPException
from api.schemas import DebateRequest, DebateResponse, FrameworkResult, DebateVerdict
from frameworks.langgraph_runner import LangGraphRunner
from frameworks.autogen_runner import AutoGenRunner
from frameworks.semantic_kernel_runner import SemanticKernelRunner
from evaluator.meta_evaluator import MetaEvaluator
import asyncio
import time

router = APIRouter()

@router.post("/debate", response_model=DebateResponse)
async def start_debate(request: DebateRequest):
    """
    Runs the debate across requested frameworks and returns a ranked verdict.
    Tracks latency for each framework execution.
    """
    results = {}
    
    # Initialize Runners
    runners = {
        "langgraph": LangGraphRunner(),
        "autogen": AutoGenRunner(),
        "semantic_kernel": SemanticKernelRunner()
    }
    
    # Filter by requested frameworks
    active_runners = {k: v for k, v in runners.items() if k in request.frameworks}
    
    async def run_with_timing(name: str, runner, topic: str):
        """Run framework and track execution time"""
        start_time = time.perf_counter()
        try:
            result = await runner.run_debate(topic)
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            # Update result with latency
            result.latency_ms = elapsed_ms
            return name, result
        except Exception as e:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            print(f"Error in {name}: {e}")
            return name, FrameworkResult(framework=name, conversation=[], latency_ms=elapsed_ms)

    tasks = [run_with_timing(name, runner, request.topic) for name, runner in active_runners.items()]
    runner_results = await asyncio.gather(*tasks)
    
    for name, res in runner_results:
        results[name] = res
        
    # Evaluate with hybrid scoring (LLM + Algorithmic)
    evaluator = MetaEvaluator()
    verdict = await evaluator.evaluate_debates(request.topic, results)
    
    response = DebateResponse(
        winner=verdict.winner,
        explanation=verdict.explanation,
        scores=verdict.scores,
        results=results
    )
    
    return response
