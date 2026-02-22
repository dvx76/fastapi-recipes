from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .db import engine
from .models import Base
from .routers import auth, ingredients, menu, recipes


def create_app() -> FastAPI:
    app = FastAPI(title="Recipe Box")

    Base.metadata.create_all(bind=engine)

    base_dir = Path(__file__).resolve().parents[1]
    app.mount(
        "/static",
        StaticFiles(directory=str(base_dir / "static")),
        name="static",
    )

    @app.get("/")
    def root() -> FileResponse:
        return FileResponse(str(base_dir / "static" / "index.html"))

    app.include_router(recipes.router)
    app.include_router(ingredients.router)
    app.include_router(menu.router)
    app.include_router(auth.router)

    return app


app = create_app()
