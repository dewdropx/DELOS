from groq import AsyncGroq
from app.core.config import settings
from app.LLM.base import BaseLLMProvider

class GroqProvider(BaseLLMProvider):
    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not configured")

        self.client = AsyncGroq(
            api_key = settings.GROQ_API_KEY
        )

        self.model = settings.GROQ_MODEL

    async def generate_response(self, messages: list[dict[str, str]]) -> str:
        completion = await self.client.chat.completions.create(
            model = self.model,
            messages = messages
        )

        response = completion.choices[0].message.content

        if not response:
            raise RuntimeError("the LLM returned an empty response")

        return response