from openai import OpenAI

from app.core.config import settings


class LLMService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    def explain(self, system_prompt: str, user_prompt: str) -> str:
        if not settings.enable_llm or self.client is None:
            return "LLM explanation is disabled. Deterministic findings remain available."

        response = self.client.responses.create(
            model=settings.openai_model,
            instructions=system_prompt,
            input=user_prompt,
        )
        return response.output_text
