
from typing import NoReturn

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import Ingredient
from app.schemas import IngredientCreate, IngredientRead

router = APIRouter(tags=["ingredients"])


def _todo(endpoint: str) -> NoReturn:
    raise HTTPException(
        status_code=501,
        detail=f"TODO for student exercise: implement {endpoint}",
    )


@router.get("/api/ingredients", response_model=list[IngredientRead])
def api_list_ingredients(db: Session = Depends(get_db)) -> list[Ingredient]:
    _ = db
    _todo("GET /api/ingredients")


@router.post("/api/ingredients", response_model=IngredientRead)
def api_create_ingredient(
    payload: IngredientCreate,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Ingredient:
    _ = (payload, db, _user)
    _todo("POST /api/ingredients")


@router.delete("/api/ingredients/{ingredient_id}")
def api_delete_ingredient(
    ingredient_id: int,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> dict[str, str]:
    _ = (ingredient_id, db, _user)
    _todo("DELETE /api/ingredients/{ingredient_id}")
