from .client import LLMClient
from ..config.config import settings
from openai import AsyncOpenAI
import json
import re
from typing import Dict, Any

class OpenAIClient(LLMClient):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.APINEX_API_KEY, base_url=settings.APINEX_BASE_URL)

    async def generate_text(self, prompt: str, system_prompt: str = "") -> str:
        response = await self.client.chat.completions.create(
            model=settings.APINEX_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content

    async def generate_structured(self, prompt: str, response_format: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[LLM] Generating structured response...")
        try:
            response = await self.client.chat.completions.create(
                model=settings.APINEX_MODEL,
                messages=[
                    {"role": "user", "content": prompt + "\n\nCRITICAL: Return ONLY valid JSON with no extra commentary."},
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
        except Exception as e:
            print(f"[LLM] Structured call failed, retrying without json_object response_format: {e}")
            response = await self.client.chat.completions.create(
                model=settings.APINEX_MODEL,
                messages=[
                    {"role": "user", "content": prompt + "\n\nCRITICAL: Return ONLY a valid JSON object starting with { and ending with }."},
                ],
            )
            content = response.choices[0].message.content

        print(f"[LLM] Response received. Cleaning content...")
        content = content.replace("```json", "").replace("```", "").strip()

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            print(f"[LLM] JSON decode failed. Attempting regex substring extraction...")
            match = re.search(r'\{.*\}', content, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(0))
                except Exception:
                    pass
            # Fallback structured output
            print(f"[LLM] Fallback to default structure.")
            return {"subquestions": [prompt]}
