# Recipe Box — API-first exercise spec

## Purpose

This is a teaching exercise: students implement a FastAPI backend that exposes a JSON API.
A small “no build” SPA frontend (Bootstrap + vanilla JS) is provided and consumes the API.

Key learning goals:

- FastAPI routing and validation (`response_model`, `HTTPException`)
- SQLAlchemy + SQLite persistence with a DB dependency
- OAuth2 password grant flow (`/token`) and JWT-protected endpoints
- Writing basic tests with `pytest` and `fastapi.testclient.TestClient`

## Runtime contract

- The app is served from the same origin as the API.
- `GET /` serves `recipes_app/static/index.html`.
- `/static/*` serves JS/CSS assets.

## Demo auth

- Hardcoded demo user:
  - `alice / secret`
- OAuth2 password grant endpoint:
  - `POST /token` with form-encoded body (`username`, `password`)
  - Response: `{ "access_token": "...", "token_type": "bearer" }`

## Data model

### Recipe

- `id: int`
- `title: str` (min length 3)
- `description: str | null`
- `prep_time_minutes: int` (>= 0)
- `difficulty: str`
- `allergens: str` (CSV)

### Ingredient

- `id: int`
- `name: str` (unique)
- `default_unit: str`

### RecipeIngredient

Join table:

- `recipe_id: int`
- `ingredient_id: int`
- `amount: float` (> 0)
- `unit: str`

### Bonus: MenuPlan

- `id: int`
- `day: str` (`YYYY-MM-DD`)
- `recipe_id: int`
- `label: str` (default: `quick`)

## API endpoints

### Auth

- `POST /token`
- `GET /users/me`

### Recipes

- `GET /api/recipes?search=...`
- `POST /api/recipes` (auth)
- `GET /api/recipes/{id}`
- `PUT /api/recipes/{id}` (auth)
- `DELETE /api/recipes/{id}` (auth)
- `POST /api/recipes/{id}/ingredients` (auth)
  - body: `{ "ingredient_id": int, "amount": float, "unit": str }`
  - returns: updated `RecipeRead`

### Ingredients

- `GET /api/ingredients`
- `POST /api/ingredients` (auth)

### Bonus: Menu

- `GET /api/menu?label=...` (label defaults to `quick`)
- `POST /api/menu` (auth)

## Test expectations

Minimum tests:

1) `POST /token` success
2) `POST /api/recipes` without token → 401
3) `POST /api/recipes` with token → 200 + correct JSON
4) `GET /api/recipes/{missing}` → 404
5) Bonus: `GET /api/menu` without label → label is `quick`

