
from typing import NoReturn

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import get_db
from app.models import Recipe
from app.schemas import RecipeCreate, RecipeRead

router = APIRouter(tags=["recipes"])


class AddIngredientPayload(BaseModel):
    ingredient_id: int
    amount: float = Field(gt=0)
    unit: str = Field(min_length=1, max_length=50)


def _todo(endpoint: str) -> NoReturn:
    raise HTTPException(
        status_code=501,
        detail=f"TODO for student exercise: implement {endpoint}",
    )


@router.get("/api/recipes", response_model=list[RecipeRead])
def api_list_recipes(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[Recipe]:
    _ = (search, db)
    _todo("GET /api/recipes")


@router.get("/api/recipes/{recipe_id}", response_model=RecipeRead)
def api_get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> Recipe:
    _ = (recipe_id, db)
    _todo("GET /api/recipes/{recipe_id}")


@router.post("/api/recipes", response_model=RecipeRead)
async def api_create_recipe(
    payload: RecipeCreate,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Recipe:
    _ = (payload, db, _user)
    _todo("POST /api/recipes")


@router.delete("/api/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
async def api_delete_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> None:
    _ = (recipe_id, db, _user)
    _todo("DELETE /api/recipes/{recipe_id}")


@router.post("/api/recipes/{recipe_id}/ingredients", response_model=RecipeRead)
def api_add_ingredient_to_recipe(
    recipe_id: int,
    payload: AddIngredientPayload,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_user),
) -> Recipe:
    _ = (recipe_id, payload, db, _user)
    _todo("POST /api/recipes/{recipe_id}/ingredients")
