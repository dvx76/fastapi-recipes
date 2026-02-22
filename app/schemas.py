from __future__ import annotations

from pydantic import BaseModel, Field


class IngredientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    default_unit: str = Field(default="g", min_length=1, max_length=50)


class IngredientRead(BaseModel):
    id: int
    name: str
    default_unit: str

    model_config = {"from_attributes": True}


class RecipeIngredientCreate(BaseModel):
    ingredient_id: int
    amount: float = Field(gt=0)
    unit: str = Field(min_length=1, max_length=50)


class RecipeIngredientRead(BaseModel):
    ingredient: IngredientRead
    amount: float
    unit: str

    model_config = {"from_attributes": True}


class RecipeCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    prep_time_minutes: int = Field(ge=0, default=0)
    difficulty: str = Field(default="easy", min_length=1, max_length=50)
    allergens: str = Field(default="", max_length=500)


class RecipeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    prep_time_minutes: int | None = Field(default=None, ge=0)
    difficulty: str | None = Field(default=None, min_length=1, max_length=50)
    allergens: str | None = Field(default=None, max_length=500)


class RecipeRead(BaseModel):
    id: int
    title: str
    description: str | None
    prep_time_minutes: int
    difficulty: str
    allergens: str
    ingredients: list[RecipeIngredientRead] = []

    model_config = {"from_attributes": True}

