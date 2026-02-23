from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AppState:
    token: str | None = None
    recipes: list[dict] = field(default_factory=list)
    ingredients: list[dict] = field(default_factory=list)
    selected_recipe: dict | None = None
    menu: dict | None = None

