from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session

from app.database import get_session
from app.models import Milestone, Project

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


@router.post("/projects/{project_id}/milestones")
def add_milestone(
    project_id: int,
    title: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    milestone_date: Annotated[str, Form()] = "",
    session: Session = Depends(get_session),
):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404)
    m = Milestone(
        project_id=project_id,
        title=title.strip(),
        description=description.strip(),
        milestone_date=date.fromisoformat(milestone_date) if milestone_date else date.today(),
    )
    session.add(m)
    session.commit()
    return RedirectResponse(f"/projects/{project_id}", status_code=303)


@router.post("/milestones/{milestone_id}/toggle", response_class=HTMLResponse)
def toggle_milestone(
    milestone_id: int,
    request: Request,
    session: Session = Depends(get_session),
):
    m = session.get(Milestone, milestone_id)
    if not m:
        raise HTTPException(status_code=404)
    m.completed = not m.completed
    session.add(m)
    session.commit()
    session.refresh(m)
    return templates.TemplateResponse(
        request,
        "partials/milestone_item.html",
        {"milestone": m},
    )


@router.post("/milestones/{milestone_id}/delete")
def delete_milestone(milestone_id: int, session: Session = Depends(get_session)):
    m = session.get(Milestone, milestone_id)
    if not m:
        raise HTTPException(status_code=404)
    project_id = m.project_id
    session.delete(m)
    session.commit()
    return RedirectResponse(f"/projects/{project_id}", status_code=303)
