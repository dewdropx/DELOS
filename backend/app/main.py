from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import health, system, apps, chat
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title = settings.APP_NAME,
    version = settings.APP_VERSION,
    description = "local AI-powered desktop assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
)

app.include_router(health.router)
app.include_router(system.router)
app.include_router(apps.router)
app.include_router(chat.router)