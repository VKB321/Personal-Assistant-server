from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from config import settings
from services.rate_limit import limiter
from routers.auth_router import router as auth_router
from routers.chat_router import router as chat_router
from routers.tasks_router import router as tasks_router

app = FastAPI(title="Personal Assistant API")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def health_check():
    return {"status": "ok", "service": "personal-assistant-api"}


app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(tasks_router)
