import json
from typing import Any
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

    async def generate_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict] | None = None
    ) -> dict:
        request_params = {
            "model": self.model,
            "messages": messages
        }

        if tools:
            request_params["tools"] = tools
            request_params["tool_choice"] = "auto"
            request_params["parallel_tool_calls"] = False

        completion = await self.client.chat.completions.create(
            **request_params
        )

        response_message = completion.choices[0].message
        tool_calls = []

        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                tool_calls.append({
                    "id": tool_call.id,
                    "name": tool_call.function.name,
                    "arguments": arguments
                })

        return {
            "content": response_message.content,
            "tool_calls": tool_calls
        }

    async def generate_response(
        self,
        messages: list[dict[str, Any]]
    ) -> str:
        completion = await self.generate_completion(messages)
        response = completion["content"]

        if not response:
            raise RuntimeError("The LLM returned an empty response.")

        return response