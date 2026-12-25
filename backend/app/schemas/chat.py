from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    message: str = Field(min_length = 1)

class PendingAction(BaseModel):
    token: str
    action: str
    pid: int
    name: str
    expires_at: float

class ChatResponse(BaseModel):
    response: str
    pending_action: Optional[PendingAction] = None