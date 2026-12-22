from pydantic import BaseModel, Field

class LaunchApplicationRequest(BaseModel):
    application: str = Field(min_length = 1)

class LaunchApplicationResponse(BaseModel):
    application: str
    pid: int
    status: str

class LaunchDiscoveredApplicationResponse(BaseModel):
    application: str
    status: str
    method: str