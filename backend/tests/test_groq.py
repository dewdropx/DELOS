import asyncio
from app.LLM.groq_provider import GroqProvider

async def main():
    provider = GroqProvider()

    messages = [
        {
            "role": "user",
            "content": "Introduce yourself as DELOS in one sentence."
        }
    ]

    response = await provider.generate_response(messages)
    print(response)

asyncio.run(main())