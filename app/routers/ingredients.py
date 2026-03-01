
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import Ingredient, RecipeIngredient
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


@router.delete("/api/ingredients/{ingredient_id}")
def api_delete_ingredient(
    ingredient_id: int,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> dict[str, str]:
    ingredient = db.scalar(select(Ingredient).where(Ingredient.id == ingredient_id))
    if ingredient is None:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    in_use = db.scalar(
        select(RecipeIngredient).where(RecipeIngredient.ingredient_id == ingredient_id)
    )
    if in_use is not None:
        raise HTTPException(
            status_code=409,
            detail="Ingredient can't be deleted because it's still used in recipes.",
        )

    db.delete(ingredient)
    db.commit()
    return {"status": "deleted"}
