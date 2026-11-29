import asyncio
import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.chat.router import router as chat_router
from app.api.identify.router import router as identify_router
from app.api.users.router import router as user_router
from app.core.config import settings
from app.core.exceptions import AppError
from app.services.limiter import limiter
from app.services.s3 import get_s3_client
from bot.main import main as bot_main


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with get_s3_client() as s3_client:
        await s3_client.head_bucket(Bucket=settings.S3_BUCKET_NAME)
    yield


app = FastAPI(
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
)
app.state.limiter = limiter


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(RateLimitExceeded)
async def handle_rate_limit_exceeded(
    request: Request, exc: RateLimitExceeded
) -> Response:
    return _rate_limit_exceeded_handler(request, exc)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip() for origin in settings.CORS_ALLOWED_ORIGINS if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "X-Telegram-Init-Data",
        "X-Bot-Secret",
        "X-Telegram-User-Id",
    ],
)


app.include_router(identify_router)
app.include_router(chat_router)
app.include_router(user_router)


async def start_app():
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        log_level="info",
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
    server = uvicorn.Server(config)
    await server.serve()


async def start_bot():
    await bot_main()


async def main():
    async with asyncio.TaskGroup() as tg:
        tg.create_task(start_app())
        tg.create_task(start_bot())


if __name__ == "__main__":
    asyncio.run(main())
