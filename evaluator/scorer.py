"""
Algorithmic Scorer for Framework Evaluation

This module provides objective metrics that can be calculated without LLM evaluation.
"""

from typing import Dict, List
from api.schemas import FrameworkResult, EvaluationScore
import re


# Weights for final score calculation
WEIGHTS = {
    "reasoning_quality": 0.25,
    "factual_accuracy": 0.20,
    "structure": 0.15,
    "tool_usage": 0.05,
    "consistency": 0.15,
    "latency": 0.20
}


def calculate_structure_score(result: FrameworkResult) -> float:
    """
    Calculate structure score based on format adherence.
    Checks for: proper agent contributions, bullet points, headers, etc.
    """
    score = 10.0
    conversation = result.conversation
    
    # Check if all 4 expected agents responded
    expected_agents = {"Pro Agent", "Con Agent", "Fact Checker", "Judge"}
    present_agents = {msg.agent_name for msg in conversation}
    
    missing = expected_agents - present_agents
    score -= len(missing) * 2.0  # -2 for each missing agent
    
    # Check for structured content (bullets, numbered points)
    for msg in conversation:
        content = msg.content
        # Bonus for using structure markers
        if re.search(r'[\-\*•]|\d+\.', content):
            score += 0.25
        # Penalty for very short responses
        if len(content) < 50:
            score -= 0.5
    
    return max(0.0, min(10.0, score))


def calculate_consistency_score(result: FrameworkResult) -> float:
    """
    Calculate consistency score: did all agents respond appropriately?
    """
    conversation = result.conversation
    
    if not conversation:
        return 0.0
    
    # Base score on number of valid responses
    expected_count = 4
    actual_count = len(conversation)
    
    base_score = (actual_count / expected_count) * 10.0
    
    # Check if each agent stayed in role (basic keyword check)
    role_adherence_bonus = 0.0
    for msg in conversation:
        name = msg.agent_name.lower()
        content = msg.content.lower()
        
        if "pro" in name and ("favor" in content or "support" in content or "argument" in content):
            role_adherence_bonus += 0.5
        elif "con" in name and ("against" in content or "risk" in content or "concern" in content):
            role_adherence_bonus += 0.5
        elif "fact" in name and ("verif" in content or "true" in content or "false" in content):
            role_adherence_bonus += 0.5
        elif "judge" in name and ("winner" in content or "verdict" in content or "decide" in content):
            role_adherence_bonus += 0.5
    
    return max(0.0, min(10.0, base_score + role_adherence_bonus))


def calculate_latency_score(latency_ms: float, all_latencies: List[float]) -> float:
    """
    Calculate latency score: faster is better, normalized across frameworks.
    Uses inverse ranking: fastest gets 10, slowest gets proportionally less.
    """
    if not all_latencies or latency_ms == 0:
        return 5.0  # Default middle score
    
    min_latency = min(all_latencies)
    max_latency = max(all_latencies)
    
    if max_latency == min_latency:
        return 10.0  # All equal
    
    # Inverse normalization: fastest = 10, slowest = lower
    # Score = 10 - ((current - min) / (max - min)) * 5
    # This gives range of 5-10 (we don't want to penalize too harshly)
    normalized = (latency_ms - min_latency) / (max_latency - min_latency)
    score = 10.0 - (normalized * 5.0)
    
    return max(0.0, min(10.0, score))


def calculate_total_score(scores: Dict[str, float]) -> float:
    """
    Calculate weighted total score.
    Formula: sum(weight_i * score_i) for all metrics
    """
    total = 0.0
    for metric, weight in WEIGHTS.items():
        total += weight * scores.get(metric, 0.0)
    
    # Normalize to 0-10 scale
    return round(total, 1)


def build_evaluation_score(
    reasoning_quality: float,
    factual_accuracy: float,
    tool_usage: float,
    result: FrameworkResult,
    all_latencies: List[float]
) -> EvaluationScore:
    """
    Build complete EvaluationScore combining LLM and algorithmic metrics.
    """
    structure = calculate_structure_score(result)
    consistency = calculate_consistency_score(result)
    latency = calculate_latency_score(result.latency_ms, all_latencies)
    
    scores = {
        "reasoning_quality": reasoning_quality,
        "factual_accuracy": factual_accuracy,
        "structure": structure,
        "tool_usage": tool_usage,
        "consistency": consistency,
        "latency": latency
    }
    
    total = calculate_total_score(scores)
    
    return EvaluationScore(
        reasoning_quality=round(reasoning_quality, 1),
        factual_accuracy=round(factual_accuracy, 1),
        structure=round(structure, 1),
        tool_usage=round(tool_usage, 1),
        consistency=round(consistency, 1),
        latency=round(latency, 1),
        total=total
    )
