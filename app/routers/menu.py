
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import MenuPlan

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
