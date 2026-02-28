# Agent Handoff: `fastapi-recipes`

This repository contains a small FastAPI “Recipe Box” exercise app used for teaching.
The focus is **API-first JSON** plus a **Python Flet desktop frontend**.

## Goals

- Provide a clean reference implementation of:
  - FastAPI routing and `response_model`
  - Pydantic validation
  - SQLAlchemy + SQLite persistence
  - OAuth2 password grant flow (`/token`) + JWT auth
  - Basic automated tests (`pytest` + `TestClient`)
  - A simple desktop UI with Flet that consumes the API
- Keep everything runnable in minutes, suitable for a 1–2 hour student exercise.

## Non-goals

- No HTMX/Jinja server-rendered templates.
- No JS SPA build tooling (no npm, no Vite).
- No SSE/WebSockets.
- No full user management (only a demo user).

## Working directory

Run everything from:

- `/Users/dfabrice/dev/github/fastapi-recipes`

`uv` is the package manager and runner.

## How to run

Start the API server:

```bash
cd /Users/dfabrice/dev/github/fastapi-recipes
uv run fastapi dev
```

Start the Flet desktop app (in another terminal):

```bash
cd /Users/dfabrice/dev/github/fastapi-recipes
uv run python -m flet_app.main
```

For hot reload while iterating on the Flet app:

```bash
cd /Users/dfabrice/dev/github/fastapi-recipes
uv run flet run -m -d -r flet_app.main
```

## How to test

```bash
cd /Users/dfabrice/dev/github/fastapi-recipes
uv run pytest -q
```

## App structure

- `app/main.py`
  - Creates the FastAPI app.
  - Registers API routers.
  - Does **not** serve a web frontend from `/`.
- `app/db.py`
  - SQLAlchemy engine + `SessionLocal`.
  - Uses env var `RECIPE_DB` when set, otherwise defaults to local SQLite.
- `app/models.py`
  - SQLAlchemy models:
    - `Recipe`, `Ingredient`, `RecipeIngredient`
    - Bonus: `MenuPlan`
- `app/schemas.py`
  - Pydantic schemas for request/response.
- `app/auth.py`
  - OAuth2 password grant (`OAuth2PasswordBearer(tokenUrl="/token")`).
  - JWT creation/verification.
  - Hardcoded demo user.
- `app/routers/auth.py`
  - `POST /token` (password grant)
  - `GET /users/me`
- `app/routers/recipes.py`
  - JSON endpoints for recipes + add ingredient to recipe.
- `app/routers/ingredients.py`
  - JSON endpoints for ingredients.
- `app/routers/menu.py`
  - Bonus JSON endpoints for menu planning.
- `flet_app/main.py`
  - Flet app entrypoint and app-level view switching.
- `flet_app/api.py`
  - HTTP client wrapper for backend API calls.
- `flet_app/views/`
  - Screen implementations (`login`, `recipes`, `ingredients`, `menu`).
- `flet_app/widgets/ui.py`
  - Shared UI helpers (snackbars, confirm dialog).

## Auth behavior (important)

- Demo credentials are hardcoded for the exercise:
  - username: `alice`
  - password: `secret`
- The frontend obtains a token using:
  - `POST /token` with `Content-Type: application/x-www-form-urlencoded`
  - fields: `username`, `password`
- API calls include:
  - `Authorization: Bearer <token>`
- Token is kept in-memory in the Flet app state.

If an API call returns `401`, the Flet app should clear auth state and return to login.

## API contract (frontend expectations)

The Flet app expects these JSON endpoints:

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

- Keep API routes JSON-first and stable; the Flet app is coupled to them.
- Prefer explicit `response_model=` on JSON endpoints.
- Keep backend changes minimal when making frontend changes.
- Avoid adding JS frontend tooling unless explicitly requested.
- Keep scope small (this is course material).

## Future enhancements (safe)

- Improve schema typing for difficulty (enum).
- Add `PATCH` for partial updates.
- Add `DELETE /api/recipes/{id}/ingredients/{ingredient_id}`.
- Improve Flet responsive layout switching for very narrow widths.
