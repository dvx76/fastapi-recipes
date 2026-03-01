# fastapi-recipes

A small FastAPI + Flet “Recipe Box” teaching project focused on API-first JSON, auth, and SQLite-backed CRUD.

## Run backend (FastAPI)

```bash
uv run fastapi dev
```

## Run frontend (Flet desktop)

```bash
uv run python -m flet_app.main
```

## Frontend hot reload

```bash
uv run flet run -m -d -r flet_app.main
```

## Student Exercise

Implement the missing backend API routes in `app/routers/recipes.py` and `app/routers/ingredients.py`.

- Do not modify tests.
- Do not modify frontend code in `flet_app/`.
- Use the existing models/schemas/auth helpers.
- Run tests frequently:

```bash
uv run pytest -q
```

Goal: make all tests pass by completing only application backend code.
