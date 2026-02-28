# Recipe Box — API-first + Flet desktop exercise spec

## Purpose

This is a teaching exercise: students implement a FastAPI backend that exposes a JSON API,
and a small Python Flet desktop frontend that consumes the API.

Key learning goals:

- FastAPI routing and validation (`response_model`, `HTTPException`)
- SQLAlchemy + SQLite persistence with a DB dependency
- OAuth2 password grant flow (`/token`) and JWT-protected endpoints
- Writing basic tests with `pytest` and `fastapi.testclient.TestClient`
- Building a desktop client UI in Flet that integrates with the API

## Runtime contract

- Backend is API-first and served by FastAPI.
- `uv run fastapi dev` should auto-discover and run `app.main:app`.
- Frontend is a separate Flet desktop app launched from `flet_app/main.py`.
- Backend does not need to serve static web assets from `/`.

## Demo auth

- Hardcoded demo user:
  - `alice / secret`
- OAuth2 password grant endpoint:
  - `POST /token` with form-encoded body (`username`, `password`)
  - Response: `{ "access_token": "...", "token_type": "bearer" }`
- Desktop app stores token in memory and sends bearer auth on protected routes.

## Data model

### Recipe

- `id: int`
- `title: str` (min length 3)
- `description: str | null`
- `prep_time_minutes: int` (>= 0)
- `difficulty: str`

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

## Frontend requirements (Flet)

- Login screen with username/password and sign-in action via `/token`.
- Recipes screen:
  - list/search recipes
  - select recipe to view details
  - create recipe
  - delete recipe
  - add ingredient to selected recipe
- Ingredients screen:
  - list ingredients
  - create ingredient
- Menu screen:
  - load menu by label (default `quick`)
- Show user feedback for errors/success (snackbar/dialog patterns).
- Keep window usable at small dimensions (mobile-like size on desktop).

## Run commands

- API server:
  - `uv run fastapi dev`
- Flet desktop app:
  - `uv run python -m flet_app.main`
- Flet hot reload:
  - `uv run flet run -m -d -r flet_app.main`

## Test expectations

Minimum backend tests:

1. `POST /token` success
2. `POST /api/recipes` without token -> 401
3. `POST /api/recipes` with token -> 200 + correct JSON
4. `GET /api/recipes/{missing}` -> 404
5. Bonus: `GET /api/menu` without label -> label is `quick`
