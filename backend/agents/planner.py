from .base import BaseAgent
from typing import Any, Dict
from ..llm.client import LLMClient

class ResearchPlanner(BaseAgent):
    def __init__(self, llm_client: LLMClient):
        super().__init__(name="Planner")
        self.llm_client = llm_client

    async def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        question = state.get("question")
        prompt = f"""
Decompose the following research question into 3 specific subquestions for search planning.
Research Question: {question}

Return a JSON object with a single key 'subquestions' containing a list of objects or strings representing the search queries. Example format:
{{
  "subquestions": [
    {{"question": "first search query"}},
    {{"question": "second search query"}}
  ]
}}
"""

        plan = await self.llm_client.generate_structured(prompt, {"type": "json"})
        return {"plan": plan}
