from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import MenuPlan, Recipe

DEFAULT_LABEL = "quick"

router = APIRouter(tags=["menu"])


@router.get("/api/menu")
def api_list_menu(
    label: str = Query(default=DEFAULT_LABEL),
    db: Session = Depends(get_db),
):
    items = list(
        db.scalars(
            select(MenuPlan).where(MenuPlan.label == label).order_by(MenuPlan.day.asc())
        )
    )
    return {
        "label": label,
        "items": [
            {
                "id": item.id,
                "day": item.day,
                "label": item.label,
                "recipe_id": item.recipe_id,
            }
            for item in items
        ],
    }


@router.post("/api/menu")
async def api_add_menu_item(
    day: date,
    recipe_id: int,
    label: str = Form(default=DEFAULT_LABEL),
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
):
    recipe = db.scalar(select(Recipe).where(Recipe.id == recipe_id))
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    item = MenuPlan(day=day.isoformat(), recipe_id=recipe.id, label=label)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"id": item.id, "day": item.day, "label": item.label, "recipe_id": item.recipe_id}
