from fastapi import APIRouter
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix = "/chat", tags = ["Chat"])

@router.post("/", response_model = ChatResponse)
async def chat(request: ChatRequest):
    message = request.message.strip()
    response = f"I recieved your message: {message}"

    return ChatResponse(response = response)