from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse
from app.LLM.groq_provider import GroqProvider
from app.assistant.prompts import SYSTEM_PROMPT

router = APIRouter(prefix = "/chat", tags = ["Chat"])

@router.post("/", response_model = ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()
    provider = GroqProvider()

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

    response = await provider.generate_response(messages)
    return ChatResponse(response = response)