# project_manager

Single-user local project management tool. Dashboard-at-a-glance view of ongoing
projects, each with an explicit end condition and milestones plotted along the way.

## Stack

- FastAPI + Jinja2 + HTMX (server-rendered, no JS build step)
- SQLite via SQLModel
- uv for dependency management

## Run

```bash
uv sync
uv run project-manager
```

Open http://127.0.0.1:7777
