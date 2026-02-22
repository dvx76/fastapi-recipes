from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.auth import get_current_user
from app.db import get_db
from app.models import Ingredient, Recipe, RecipeIngredient
from app.schemas import (
    RecipeCreate,
    RecipeRead,
    RecipeUpdate,
)

router = APIRouter(tags=["recipes"])


class AddIngredientPayload(BaseModel):
    ingredient_id: int
    amount: float = Field(gt=0)
    unit: str = Field(min_length=1, max_length=50)


def _get_recipe_or_404(db: Session, recipe_id: int) -> Recipe:
    recipe = db.scalar(
        select(Recipe)
        .where(Recipe.id == recipe_id)
        .options(selectinload(Recipe.ingredients).selectinload(RecipeIngredient.ingredient))
    )
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.get("/api/recipes", response_model=list[RecipeRead])
def api_list_recipes(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Recipe]:
    stmt = select(Recipe).order_by(Recipe.title.asc())
    if search:
        stmt = stmt.where(Recipe.title.ilike(f"%{search}%"))

    return list(
        db.scalars(
            stmt.options(
                selectinload(Recipe.ingredients).selectinload(RecipeIngredient.ingredient)
            )
        )
    )


@router.get("/api/recipes/{recipe_id}", response_model=RecipeRead)
def api_get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> Recipe:
    return _get_recipe_or_404(db, recipe_id)


@router.post("/api/recipes", response_model=RecipeRead)
async def api_create_recipe(
    payload: RecipeCreate,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Recipe:
    recipe = Recipe(
        title=payload.title,
        description=payload.description,
        prep_time_minutes=payload.prep_time_minutes,
        difficulty=payload.difficulty,
        allergens=payload.allergens,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return _get_recipe_or_404(db, recipe.id)


@router.put("/api/recipes/{recipe_id}", response_model=RecipeRead)
async def api_update_recipe(
    recipe_id: int,
    payload: RecipeUpdate,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Recipe:
    recipe = _get_recipe_or_404(db, recipe_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(recipe, key, value)
    db.commit()
    return _get_recipe_or_404(db, recipe_id)


@router.delete("/api/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def api_delete_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> None:
    recipe = db.scalar(select(Recipe).where(Recipe.id == recipe_id))
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    title = recipe.title
    db.delete(recipe)
    db.commit()
    return None


@router.post("/api/recipes/{recipe_id}/ingredients", response_model=RecipeRead)
def api_add_ingredient_to_recipe(
    recipe_id: int,
    payload: AddIngredientPayload,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Recipe:
    recipe = _get_recipe_or_404(db, recipe_id)
    ingredient = db.scalar(select(Ingredient).where(Ingredient.id == payload.ingredient_id))
    if ingredient is None:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    association = RecipeIngredient(
        recipe_id=recipe.id,
        ingredient_id=ingredient.id,
        amount=payload.amount,
        unit=payload.unit,
    )
    db.add(association)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Ingredient already added")

    return _get_recipe_or_404(db, recipe_id)
