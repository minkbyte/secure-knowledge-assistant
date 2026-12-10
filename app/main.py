from fastapi import FastAPI

from app.api.routes.ask import router as ask_router
from app.config.settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)

    @app.get("/health")
    def health():
        return {"status": "ok", "app": settings.app_name}

    app.include_router(ask_router)
    return app


app = create_app()