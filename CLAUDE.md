# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Dependencies are managed with **uv** (not pip/poetry). The dev server port is **7777** and the project intentionally binds to `127.0.0.1` only — it is designed as a single-user local tool, not something to expose.

```bash
uv sync                                                          # install / sync deps from uv.lock
uv run project-manager                                           # run the app (port 7777, reload on)
uv run uvicorn app.main:app --host 127.0.0.1 --port 7777 --reload  # equivalent, with more control
```

To reset state during development, delete `project_manager.db` — it is re-created on next startup via `init_db()`.

There is no test suite, linter, or formatter configured yet. Do not invent commands for these; add the tooling first if the user asks.

## Architecture

The app is a **server-rendered FastAPI + Jinja2 + HTMX** stack over SQLite (SQLModel). There is no JavaScript build step and no SPA — all interactivity is driven by HTMX swapping server-rendered HTML fragments.

### Request flow

`app/main.py` wires the FastAPI app, registers startup DB init via a lifespan context, mounts `/static`, and includes two routers from `app/routes/`:

- `routes/projects.py` — full-page routes (`/`, `/projects/new`, `/projects/{id}`) + status/delete POSTs that `RedirectResponse` back to the affected page.
- `routes/milestones.py` — milestone add/delete redirect back; **`POST /milestones/{id}/toggle` is special**: it returns the rendered `partials/milestone_item.html` fragment so HTMX can swap a single `<li>` in place (`hx-swap="outerHTML"`), avoiding a full reload.

### Template contract (important)

Uses Starlette 1.0's new `TemplateResponse` signature: `templates.TemplateResponse(request, name, context_dict)` — **do not** pass `request` inside the context dict (that was the pre-1.0 API and raises `TypeError: unhashable type: 'dict'`). Every new route that renders a template must follow the new form.

Templates live under `app/templates/`. `partials/` contains fragments reused by both full pages and HTMX responses — `milestone_item.html` is rendered both inside `project_detail.html`'s loop and as a standalone swap target. Keep it self-contained (no outer template assumptions) so both paths work.

### Data model

`app/models.py` defines two SQLModel tables:

- `Project` — `status` (enum: active/completed/archived), `end_condition` (free-text completion criterion — a core product concept, not a label for "done"), `target_date` (optional), `start_date`.
- `Milestone` — belongs to Project with cascade delete. `milestone_date` drives the dashboard timeline dots (sorted by this field, not by `created_at`).

Progress is computed in templates from `project.milestones` via Jinja `selectattr("completed")` — no denormalized counter. If that gets slow, compute in the route handler instead of adding a column.

### Database

Single-file SQLite at repo root (`project_manager.db`, gitignored). `app/database.py` creates the engine with `check_same_thread=False` so FastAPI's threadpool handlers can share it, and exposes `get_session` as the FastAPI dependency used in every route. `init_db()` runs on app startup from the lifespan — model import inside that function is deliberate so metadata is registered before `create_all`.

### Frontend

No bundler. `base.html` pulls HTMX from unpkg CDN. `app/static/css/style.css` is a single hand-written stylesheet with a dark theme via CSS variables. The dashboard renders milestone progress as a timeline of colored dots — the visual is specifically the product request, not decoration, so preserve it when changing card layout.

## Product intent

Single-user local project manager. Three pillars, in priority order:

1. **Dashboard-at-a-glance** — the `/` view must stay scannable; resist adding columns or filters before proving they're needed.
2. **Project with an explicit end condition** — every project carries a free-text `end_condition`; when suggesting schema changes, keep this first-class.
3. **Milestones as dots along the way** — timeline-style, not a task list. Milestones are markers, not subtasks; don't grow them into a to-do system unless asked.
