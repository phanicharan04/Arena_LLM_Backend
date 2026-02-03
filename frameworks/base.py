from abc import ABC, abstractmethod
from typing import Dict, Any, List
from api.schemas import FrameworkResult

class DebateFramework(ABC):
    """
    Abstract Base Class for all debate frameworks.
    """
    
    @abstractmethod
    async def run_debate(self, topic: str) -> FrameworkResult:
        """
        Executes the debate simulation for the given topic.
        Returns a FrameworkResult containing the conversation history.
        """
        pass
