from __future__ import annotations

from fastapi import FastAPI

from .db import engine
from .models import Base
from .routers import auth, ingredients, menu, recipes


def create_app() -> FastAPI:
    app = FastAPI(title="Recipe Box")

    Base.metadata.create_all(bind=engine)

    app.include_router(recipes.router)
    app.include_router(ingredients.router)
    app.include_router(menu.router)
    app.include_router(auth.router)

    return app


app = create_app()
