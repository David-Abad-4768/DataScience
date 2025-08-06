"""Main entry point of the FastAPI application."""

import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from mediatr import Mediator

from app.core.database import init_db
from app.crosscutting.logger import get_logger
from app.features.auth.auth_service import AuthService
from app.features.auth.controller import AuthController
from app.features.chat.controller import ChatController
from app.features.graphics.controller import GraphicsController
from app.features.message.controller import MessageController
from app.features.processing.controller import ProcessingController
from app.features.user.controller import UserController

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database when app starts."""
    init_db()
    yield


def create_app() -> FastAPI:
    """Creates and configures the FastAPI application."""
    app_instance = FastAPI(
        title="My App",
        version="0.1.0",
        lifespan=lifespan,
    )

    app_instance.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    mediator = Mediator()
    auth_service = AuthService()

    app_instance.include_router(AuthController(auth_service).router, prefix="/auth")
    app_instance.include_router(UserController(mediator).router, prefix="/user")
    app_instance.include_router(ChatController(mediator).router, prefix="/chat")
    app_instance.include_router(
        ProcessingController(mediator).router, prefix="/processing"
    )
    app_instance.include_router(MessageController(mediator).router, prefix="/message")
    app_instance.include_router(GraphicsController(mediator).router, prefix="/graphic")

    @app_instance.get("/", include_in_schema=False)
    async def root():
        """Redirect root URL to the Swagger docs."""
        logger.info("Redirect to docs")
        return RedirectResponse("/docs")

    return app_instance


app = create_app()

if __name__ == "__main__":
    if os.getenv("DEBUG_MODE") == "true":
        import debugpy

        debugpy.listen(("0.0.0.0", 5678))
        debugpy.wait_for_client()

    uvicorn.run("app.main:app", host="0.0.0.0", port=8080)
