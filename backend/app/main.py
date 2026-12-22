from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import health, system, apps, chat

app = FastAPI(
    title = settings.APP_NAME,
    version = settings.APP_VERSION,
    description = "local AI-powered desktop assistant"
)

app.include_router(health.router)
app.include_router(system.router)
app.include_router(apps.router)
app.include_router(chat.router)