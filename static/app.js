const TOKEN_KEY = "access_token";

const state = {
  token: localStorage.getItem(TOKEN_KEY),
  view: "recipes",
  recipes: [],
  ingredients: [],
  selectedRecipe: null,
};

function setAlert(message, level = "danger") {
  const host = document.getElementById("alertHost");
  host.innerHTML = `
    <div class="alert alert-${level} alert-dismissible" role="alert">
      ${message}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
  `;
}

function setToken(token) {
  state.token = token;
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
  renderAuthStatus();
}

function renderAuthStatus() {
  const status = document.getElementById("userStatus");
  const loginBtn = document.getElementById("loginBtn");
  const logoutBtn = document.getElementById("logoutBtn");

  if (state.token) {
    status.textContent = "Logged in";
    loginBtn.classList.add("d-none");
    logoutBtn.classList.remove("d-none");
  } else {
    status.textContent = "Not logged in";
    loginBtn.classList.remove("d-none");
    logoutBtn.classList.add("d-none");
  }
}

async function apiFetch(path, options = {}) {
  const headers = new Headers(options.headers || {});
  headers.set("Accept", "application/json");
  if (options.json) {
    headers.set("Content-Type", "application/json");
  }
  if (state.token) {
    headers.set("Authorization", `Bearer ${state.token}`);
  }

  const resp = await fetch(path, {
    ...options,
    headers,
    body: options.json ? JSON.stringify(options.json) : options.body,
  });

  if (resp.status === 401) {
    setToken(null);
  }

  if (!resp.ok) {
    let detail = `${resp.status} ${resp.statusText}`;
    try {
      const payload = await resp.json();
      detail = payload.detail ? JSON.stringify(payload.detail) : JSON.stringify(payload);
    } catch {
      // ignore
    }
    throw new Error(detail);
  }

  if (resp.status === 204) return null;
  return await resp.json();
}

function setView(view) {
  state.view = view;
  document.querySelectorAll(".app-view").forEach((el) => el.classList.add("d-none"));
  document.getElementById(`view-${view}`).classList.remove("d-none");

  document.querySelectorAll("a[data-view]").forEach((a) => {
    a.classList.toggle("active", a.dataset.view === view);
  });
}

function renderRecipesTable() {
  const body = document.getElementById("recipeTableBody");
  body.innerHTML = "";
  for (const r of state.recipes) {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><button class="btn btn-link p-0" data-recipe-id="${r.id}">${escapeHtml(
      r.title
    )}</button></td>
      <td>${r.prep_time_minutes} min</td>
      <td class="text-end">
        <button class="btn btn-sm btn-outline-danger" data-delete-id="${r.id}">Delete</button>
      </td>
    `;
    body.appendChild(tr);
  }
}

function renderIngredientsTable() {
  const body = document.getElementById("ingredientTableBody");
  body.innerHTML = "";
  for (const ing of state.ingredients) {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${escapeHtml(ing.name)}</td><td>${escapeHtml(
      ing.default_unit
    )}</td>`;
    body.appendChild(tr);
  }
}

function renderIngredientSelect() {
  const sel = document.getElementById("ingredientSelect");
  sel.innerHTML = "";
  for (const ing of state.ingredients) {
    const opt = document.createElement("option");
    opt.value = ing.id;
    opt.textContent = ing.name;
    sel.appendChild(opt);
  }
}

function renderRecipeDetail() {
  const card = document.getElementById("recipeDetailCard");
  const host = document.getElementById("recipeDetail");
  if (!state.selectedRecipe) {
    card.hidden = true;
    host.innerHTML = "";
    return;
  }

  const r = state.selectedRecipe;
  const ingredientsHtml = (r.ingredients || [])
    .map((ri) => `<li>${escapeHtml(ri.ingredient.name)} — ${ri.amount} ${escapeHtml(ri.unit)}</li>`)
    .join("");

  host.innerHTML = `
    <h5>${escapeHtml(r.title)}</h5>
    <div class="text-muted">${escapeHtml(r.description || "")}</div>
    <div class="mt-2"><strong>Difficulty:</strong> ${escapeHtml(r.difficulty)}</div>
    <div><strong>Allergens:</strong> ${escapeHtml(r.allergens || "")}</div>
    <div class="mt-3">
      <strong>Ingredients</strong>
      <ul>${ingredientsHtml || "<li>No ingredients yet</li>"}</ul>
    </div>
  `;
  card.hidden = false;
}

async function loadRecipes() {
  const search = document.getElementById("recipeSearch").value.trim();
  const qs = search ? `?search=${encodeURIComponent(search)}` : "";
  state.recipes = await apiFetch(`/api/recipes${qs}`);
  renderRecipesTable();
}

async function loadIngredients() {
  state.ingredients = await apiFetch("/api/ingredients");
  renderIngredientsTable();
  renderIngredientSelect();
}

async function selectRecipe(recipeId) {
  state.selectedRecipe = await apiFetch(`/api/recipes/${recipeId}`);
  renderRecipeDetail();
}

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setup() {
  renderAuthStatus();

  document.querySelectorAll("a[data-view]").forEach((a) => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      setView(a.dataset.view);
    });
  });

  document.getElementById("loginBtn").addEventListener("click", () => {
    bootstrap.Modal.getOrCreateInstance(document.getElementById("loginModal")).show();
  });

  document.getElementById("logoutBtn").addEventListener("click", () => {
    setToken(null);
    setAlert("Logged out", "info");
  });

  document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const body = new URLSearchParams();
    body.set("username", form.get("username"));
    body.set("password", form.get("password"));

    try {
      const resp = await fetch("/token", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body,
      });
      const payload = await resp.json();
      if (!resp.ok) throw new Error(JSON.stringify(payload.detail || payload));

      setToken(payload.access_token);
      bootstrap.Modal.getOrCreateInstance(document.getElementById("loginModal")).hide();
      setAlert("Logged in", "success");
    } catch (err) {
      setAlert(`Login failed: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("recipeRefreshBtn").addEventListener("click", async () => {
    try {
      await loadRecipes();
    } catch (err) {
      setAlert(`Failed to load recipes: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("recipeSearch").addEventListener("keydown", async (e) => {
    if (e.key !== "Enter") return;
    e.preventDefault();
    try {
      await loadRecipes();
    } catch (err) {
      setAlert(`Failed to load recipes: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("recipeCreateForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const payload = {
      title: form.get("title"),
      description: form.get("description") || null,
      prep_time_minutes: Number(form.get("prep_time_minutes") || 0),
      difficulty: form.get("difficulty") || "easy",
      allergens: form.get("allergens") || "",
    };
    try {
      await apiFetch("/api/recipes", { method: "POST", json: payload });
      e.target.reset();
      setAlert("Recipe created", "success");
      await loadRecipes();
    } catch (err) {
      setAlert(`Create failed: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("recipeTableBody").addEventListener("click", async (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;

    if (btn.dataset.recipeId) {
      try {
        await selectRecipe(btn.dataset.recipeId);
      } catch (err) {
        setAlert(`Failed to load recipe: ${escapeHtml(err.message)}`);
      }
    }

    if (btn.dataset.deleteId) {
      try {
        await apiFetch(`/api/recipes/${btn.dataset.deleteId}`, { method: "DELETE" });
        setAlert("Recipe deleted", "info");
        if (state.selectedRecipe?.id == btn.dataset.deleteId) {
          state.selectedRecipe = null;
          renderRecipeDetail();
        }
        await loadRecipes();
      } catch (err) {
        setAlert(`Delete failed: ${escapeHtml(err.message)}`);
      }
    }
  });

  document.getElementById("ingredientRefreshBtn").addEventListener("click", async () => {
    try {
      await loadIngredients();
    } catch (err) {
      setAlert(`Failed to load ingredients: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("ingredientCreateForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = new FormData(e.target);
    const payload = {
      name: form.get("name"),
      default_unit: form.get("default_unit") || "g",
    };
    try {
      await apiFetch("/api/ingredients", { method: "POST", json: payload });
      e.target.reset();
      setAlert("Ingredient created", "success");
      await loadIngredients();
    } catch (err) {
      setAlert(`Create failed: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("addIngredientForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!state.selectedRecipe) {
      setAlert("Select a recipe first", "warning");
      return;
    }

    const payload = {
      ingredient_id: Number(document.getElementById("ingredientSelect").value),
      amount: Number(document.getElementById("ingredientAmount").value),
      unit: document.getElementById("ingredientUnit").value,
    };

    try {
      state.selectedRecipe = await apiFetch(
        `/api/recipes/${state.selectedRecipe.id}/ingredients`,
        { method: "POST", json: payload }
      );
      renderRecipeDetail();
      setAlert("Ingredient added", "success");
    } catch (err) {
      setAlert(`Add ingredient failed: ${escapeHtml(err.message)}`);
    }
  });

  document.getElementById("menuLoadBtn").addEventListener("click", async () => {
    try {
      const payload = await apiFetch("/api/menu");
      document.getElementById("menuOutput").textContent = JSON.stringify(payload, null, 2);
    } catch (err) {
      setAlert(`Failed to load menu: ${escapeHtml(err.message)}`);
    }
  });

  setView("recipes");
  loadIngredients().catch((err) => setAlert(`Failed to load ingredients: ${escapeHtml(err.message)}`));
  loadRecipes().catch((err) => setAlert(`Failed to load recipes: ${escapeHtml(err.message)}`));
}

document.addEventListener("DOMContentLoaded", setup);

