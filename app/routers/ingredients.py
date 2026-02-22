from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import Ingredient
from app.schemas import IngredientCreate, IngredientRead

router = APIRouter(tags=["ingredients"])


@router.get("/api/ingredients", response_model=list[IngredientRead])
def api_list_ingredients(db: Session = Depends(get_db)) -> list[Ingredient]:
    return list(db.scalars(select(Ingredient).order_by(Ingredient.name.asc())))


@router.post("/api/ingredients", response_model=IngredientRead)
def api_create_ingredient(
    payload: IngredientCreate,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Ingredient:
    ingredient = Ingredient(name=payload.name, default_unit=payload.default_unit)
    db.add(ingredient)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ingredient name must be unique")
    db.refresh(ingredient)
    return ingredient
