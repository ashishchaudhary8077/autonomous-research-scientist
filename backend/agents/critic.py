from .base import BaseAgent
from typing import Any, Dict
from ..llm.client import LLMClient

class ResearchCritic(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__(name="Critic")
        self.llm_client = llm_client

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        evidence = state.get("evidence")
        # UnicodeEncodeError fix: don't print the whole evidence if it contains unicode
        print(f"[CRITIC] ANALYZING EVIDENCE: (skipped logging to prevent encoding errors)")
        prompt = f"Analyze the following evidence for quality and contradictions and return a JSON object: {evidence}"
        analysis = await self.llm_client.generate_structured(prompt, {"type": "json"})
        print(f"[CRITIC] ANALYSIS RESULT: {analysis}")
        return {"analysis": analysis}
