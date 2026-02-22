# Agent Handoff: `fastapi-tutorial/recipes_app`

This repository contains a small FastAPI “Recipe Box” exercise app used for teaching.
The focus is **API-first JSON** plus a **static SPA frontend** (no build tooling) that consumes the API.

## Goals

- Provide a clean reference implementation of:
  - FastAPI routing and `response_model`
  - Pydantic validation
  - SQLAlchemy + SQLite persistence
  - OAuth2 password grant flow (`/token`) + JWT auth
  - Basic automated tests (`pytest` + `TestClient`)
- Keep everything runnable in minutes, suitable for a 1–2 hour student exercise.

## Non-goals

- No HTMX/Jinja server-rendered templates.
- No SSE/WebSockets.
- No frontend build tooling (no npm, no Vite).
- No full user management (only a demo user).

## Working directory

Run everything from:

- `/Users/dfabrice/dev/github/fastapi-tutorial`

`uv` is the package manager and runner.

## How to run

Start the dev server:

```bash
cd /Users/dfabrice/dev/github/fastapi-tutorial
uv run uvicorn recipes_app.app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/`

## How to test

```bash
cd /Users/dfabrice/dev/github/fastapi-tutorial
uv run pytest -q recipes_app/tests
```

## App structure

All exercise code lives under `recipes_app/`:

- `recipes_app/app/main.py`
  - Creates the FastAPI app.
  - Mounts static files on `/static`.
  - Serves the SPA at `GET /` via `FileResponse(recipes_app/static/index.html)`.
- `recipes_app/app/db.py`
  - SQLAlchemy engine + `SessionLocal`.
  - Uses env var `RECIPE_DB` when set, otherwise defaults to a local sqlite file.
- `recipes_app/app/models.py`
  - SQLAlchemy models:
    - `Recipe`, `Ingredient`, `RecipeIngredient`
    - Bonus: `MenuPlan`
- `recipes_app/app/schemas.py`
  - Pydantic schemas for request/response.
- `recipes_app/app/auth.py`
  - OAuth2 password grant (`OAuth2PasswordBearer(tokenUrl="/token")`).
  - JWT creation/verification.
  - Hardcoded demo user.
- `recipes_app/app/routers/auth.py`
  - `POST /token` (password grant)
  - `GET /users/me`
- `recipes_app/app/routers/recipes.py`
  - JSON endpoints for recipes + add ingredient to recipe.
- `recipes_app/app/routers/ingredients.py`
  - JSON endpoints for ingredients.
- `recipes_app/app/routers/menu.py`
  - Bonus JSON endpoints for menu planning.
- `recipes_app/static/index.html`
  - Bootstrap 5 SPA shell.
- `recipes_app/static/app.js`
  - Vanilla JS state management + `fetch` wrapper.
  - Handles login and Bearer token storage.
- `recipes_app/static/app.css`
  - Small CSS tweaks.

## Auth behavior (important)

- Demo credentials are hardcoded for the exercise:
  - username: `alice`
  - password: `secret`
- The frontend obtains a token using:
  - `POST /token` with `Content-Type: application/x-www-form-urlencoded`
  - fields: `username`, `password`
- The frontend stores the token in `localStorage` under `access_token`.
- API calls include:
  - `Authorization: Bearer <token>`

If an API call returns `401`, the frontend clears the token.

## API contract (frontend expectations)

The SPA expects these JSON endpoints:

- Auth:
  - `POST /token` → `{access_token, token_type}`
  - `GET /users/me` → `{username}`
- Recipes:
  - `GET /api/recipes?search=...`
  - `POST /api/recipes` (auth)
  - `GET /api/recipes/{id}`
  - `PUT /api/recipes/{id}` (auth)
  - `DELETE /api/recipes/{id}` (auth)
  - `POST /api/recipes/{id}/ingredients` (auth)
- Ingredients:
  - `GET /api/ingredients`
  - `POST /api/ingredients` (auth)
- Bonus:
  - `GET /api/menu?label=...` (default label: `quick`)
  - `POST /api/menu` (auth)

## Common pitfalls / conventions

- Keep all “public” API routes JSON-first and stable; the SPA is coupled to them.
- Prefer explicit `response_model=` on JSON endpoints.
- Avoid adding frontend tooling (npm/build steps) unless explicitly requested.
- Keep the scope small (this is course material).

## Future enhancements (safe)

- Improve schema typing for allergens (enum) and difficulty (enum).
- Add `PATCH` for partial updates.
- Add `DELETE /api/recipes/{id}/ingredients/{ingredient_id}`.
- Expand bonus MenuPlan HTML inside the SPA.

