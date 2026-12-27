from abc import ABC, abstractmethod
from typing import Any, Dict

class LLMClient(ABC):
    @abstractmethod
    async def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        pass

    @abstractmethod
    async def generate_structured(self, prompt: str, schema: Any) -> Dict[str, Any]:
        pass
