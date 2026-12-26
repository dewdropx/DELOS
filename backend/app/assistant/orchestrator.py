import json
import logging
from app.LLM.groq_provider import GroqProvider
from app.assistant.tool_registry import TOOL_DEFINITIONS
from app.assistant.tool_executor import execute_tool
from groq import(
    BadRequestError,
    RateLimitError,
    APIConnectionError,
    APIStatusError
)

logger = logging.getLogger(__name__)

async def run_assistant(messages: list[dict]) -> dict:
    provider = GroqProvider()
    conversation = messages.copy()
    pending_action = None
    max_rounds = 5

    for _ in range(max_rounds):
        try:
            completion = await provider.generate_completion(
                messages = conversation,
                tools = TOOL_DEFINITIONS
            )

        except BadRequestError as error:
            logger.exception("groq rejected the completion request")

            return {
                "response": (
                    "DELOS encountered an issue while generating a response. "
                    "The AI provider rejected the request. Please try again."
                ),
                "pending_action": None
            }

        except RateLimitError:
            logger.exception("groq API rate limit exceeded")

            return {
                "response": (
                    "DELOS is temporarily unable to process your request "
                    "because the AI provider's rate limit was reached."
                ),
                "pending_action": None
            }

        except APIConnectionError:
            logger.exception("could not connect to groq")

            return {
                "response": (
                    "DELOS couldn't connect to its AI provider. "
                    "Please check your internet connection."
                ),
                "pending_action": None
            }

        except APIStatusError:
            logger.exception("groq API returned an unsuccessful status")

            return {
                "response": (
                    "DELOS encountered an error with its AI provider. "
                    "Please try again later."
                ),
                "pending_action": None
            }

        tool_calls = completion["tool_calls"]

        if not tool_calls:
            return {
                "response": completion["content"] or "I couldn't generate a response.",
                "pending_action": pending_action
            }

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

            if(
                result.get("status") == "success"
                and isinstance(result.get("message"), dict)
                and result["message"].get("status") == "pending_confirmation"
            ):
                pending_action = result["message"]["pending_action"]

            conversation.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "name": call["name"],
                "content": json.dumps(result, ensure_ascii = False)
            })

    return {
        "response": (
            "I reached the maximum number of tool execution rounds. "
            "Please try a simpler request."
        ),
        "pending_action": pending_action
    }