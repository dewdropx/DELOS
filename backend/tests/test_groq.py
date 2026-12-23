import asyncio
from app.LLM.groq_provider import GroqProvider
from app.assistant.tool_registry import TOOL_DEFINITIONS

async def main():
    provider = GroqProvider()

    messages = [
        {
            "role": "system",
            "content": "You are DELOS. If the user asks to open an application, use the launch_application tool."
        },
        {
            "role": "user",
            "content": "Open Spotify on my computer."
        }
    ]

    completion = await provider.generate_completion(
        messages,
        tools = TOOL_DEFINITIONS
    )

    print("content:", completion["content"])
    print("tool calls:", completion["tool_calls"])

asyncio.run(main())