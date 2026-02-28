from pydantic import BaseModel, Field


class IngredientBase(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    default_unit: str = Field(default="g", min_length=1, max_length=50)


class IngredientCreate(IngredientBase):
    pass


class IngredientRead(IngredientBase):
    id: int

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


class RecipeBase(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    prep_time_minutes: int = Field(ge=0, default=0)
    difficulty: str = Field(default="easy", min_length=1, max_length=50)


class RecipeCreate(RecipeBase):
    pass


class RecipeUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    prep_time_minutes: int | None = Field(default=None, ge=0)
    difficulty: str | None = Field(default=None, min_length=1, max_length=50)


class RecipeRead(RecipeBase):
    id: int
    ingredients: list[RecipeIngredientRead] = Field(default_factory=list)

    model_config = {"from_attributes": True}
