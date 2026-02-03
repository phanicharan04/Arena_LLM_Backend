# ARENA - Multi-Framework Agent Debate Platform

ARENA is an AI-powered debate platform where multiple agent frameworks (LangGraph, AutoGen, Semantic Kernel) compete to debate a user-provided topic. 

## Key Features

- **Multi-Framework Orchestration:** Simultaneously runs agents from 3 different frameworks.
- **Dynamic Debate:** Pro, Con, Fact Checker, and Judge agents engage in a structured debate.
- **Hybrid Scoring System:**
    - **Subjective Metrics (LLM):** Reasoning Quality, Factual Accuracy, Tool Usage.
    - **Objective Metrics (Algo):** Structure, Consistency, Latency.
    - **Weighted Formula:** Calculates a final score (0-10) to determine the "winning" framework.
- **Groq Integration:** Powered exclusively by Groq LPU™ for ultra-fast inference using Llama models.
- **Latency Tracking:** Real-time visibility into the performance (ms) of each framework.

## Architecture

### Frameworks Tested
1. **LangGraph:** Graph-based state machine orchestration.
2. **AutoGen:** Multi-agent conversation framework (using OpenAI-compatible endpoint).
3. **Semantic Kernel:** Integration with Microsoft's semantic kernel (simulated pattern).

### Core Components
- **`main.py` & `api/routes.py`:** FastAPI backend handling requests and orchestration.
- **`frameworks/`:** Adapters for each agent framework.
- **`evaluator/meta_evaluator.py`:** LLM-based judge that evaluates subjective quality.
- **`evaluator/scorer.py`:** Algorithmic scorer for objective metrics.
- **`agents/prompts.py`:** Refined system prompts for optimal debate performance.

## Setup & Installation

### Prerequisites
- Python 3.10+
- Node.js & npm
- [Groq API Key](https://console.groq.com/keys)

### Backend Setup (`llm_server`)

1. **Navigate to server directory:**
   ```bash
   cd llm_server
   ```
2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Server:**
   ```bash
   python main.py
   ```
   Server runs at `http://localhost:8000`.

### Frontend Setup (`client`)

1. **Navigate to client directory:**
   ```bash
   cd client
   ```
2. **Install dependencies:**
   ```bash
   npm install
   ```
3. **Run Dev Server:**
   ```bash
   npm start
   ```
   App runs at `http://localhost:5173`.

## Scoring Formula

The final score (0-10) is calculated as:
```
Total = (Reasoning * 0.25) + (Accuracy * 0.20) + (Latency * 0.20) + (Structure * 0.15) + (Consistency * 0.15) + (Tool Usage * 0.05)
```
