"""AI Client — MiMo API communication."""

import httpx
from dataclasses import dataclass


@dataclass
class TokenUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class AIResponse:
    content: str
    usage: TokenUsage


class AIClient:
    def __init__(self, api_key, model="mimo-7b-reasoning", base_url="https://api.mimo.xiaomi.com/v1"):
        self.api_key = api_key
        self.model = model
        self.client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            timeout=120.0,
        )
        self.total_tokens = 0

    async def reason(self, prompt, chain_of_thought=True, max_tokens=8192, temperature=0.1):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an ESG and carbon analysis expert. Think step by step. Output valid JSON."},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "extra": {"chain_of_thought": chain_of_thought},
        }
        resp = await self.client.post("/chat/completions", json=payload)
        resp.raise_for_status()
        data = resp.json()
        usage = TokenUsage(**data["usage"])
        self.total_tokens += usage.total_tokens
        return AIResponse(content=data["choices"][0]["message"]["content"], usage=usage)

    async def close(self):
        await self.client.aclose()
