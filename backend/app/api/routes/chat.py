from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse
from app.LLM.groq_provider import GroqProvider
from app.assistant.prompts import SYSTEM_PROMPT
from app.assistant.orchestrator import run_assistant

router = APIRouter(prefix = "/chat", tags = ["Chat"])

@router.post("/", response_model = ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": message
        }
    ]

    response = await run_assistant(messages)
    return ChatResponse(response = response)