import json
from app.LLM.groq_provider import GroqProvider
from app.assistant.tool_registry import TOOL_DEFINITIONS
from app.assistant.tool_executor import execute_tool

async def run_assistant(messages: list[dict]) -> str:
    provider = GroqProvider()
    conversation = messages.copy()
    max_rounds = 5

    for _ in range(max_rounds):
        completion = await provider.generate_completion(
            messages = conversation,
            tools = TOOL_DEFINITIONS
        )

        tool_calls = completion["tool_calls"]

        if not tool_calls:
            return completion["content"] or "I couldn't generate a response."

        conversation.append({
            "role": "assistant",
            "content": completion["content"],
            "tool_calls": [
                {
                    "id": call["id"],
                    "type": "function",
                    "function": {
                        "name": call["name"],
                        "arguments": json.dumps(call["arguments"])
                    }
                }

                for call in tool_calls
            ]
        })

        for call in tool_calls:
            result = execute_tool(
                tool_name = call["name"],
                arguments = call["arguments"]
            )

            conversation.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "name": call["name"],
                "content": json.dumps(result, ensure_ascii = False)
            })

    return "I reached the maximum number of tool execution rounds. Please try a simpler request."