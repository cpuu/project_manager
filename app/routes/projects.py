from datetime import date
from pathlib import Path
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from app.database import get_session
from app.models import Project, ProjectStatus

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, session: Session = Depends(get_session)):
    active = session.exec(
        select(Project)
        .where(Project.status == ProjectStatus.ACTIVE)
        .order_by(Project.created_at.desc())
    ).all()
    completed = session.exec(
        select(Project)
        .where(Project.status == ProjectStatus.COMPLETED)
        .order_by(Project.created_at.desc())
    ).all()
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {"active": active, "completed": completed},
    )


@router.get("/projects/new", response_class=HTMLResponse)
def new_project_form(request: Request):
    return templates.TemplateResponse(request, "new_project.html")


@router.post("/projects")
def create_project(
    name: Annotated[str, Form()],
    description: Annotated[str, Form()] = "",
    end_condition: Annotated[str, Form()] = "",
    start_date: Annotated[Optional[str], Form()] = None,
    target_date: Annotated[Optional[str], Form()] = None,
    session: Session = Depends(get_session),
):
    project = Project(
        name=name.strip(),
        description=description.strip(),
        end_condition=end_condition.strip(),
        start_date=date.fromisoformat(start_date) if start_date else date.today(),
        target_date=date.fromisoformat(target_date) if target_date else None,
    )
    session.add(project)
    session.commit()
    session.refresh(project)
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.get("/projects/{project_id}", response_class=HTMLResponse)
def project_detail(project_id: int, request: Request, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404)
    milestones = sorted(project.milestones, key=lambda m: m.milestone_date)
    return templates.TemplateResponse(
        request,
        "project_detail.html",
        {"project": project, "milestones": milestones},
    )


@router.post("/projects/{project_id}/status")
def change_status(
    project_id: int,
    status: Annotated[str, Form()],
    session: Session = Depends(get_session),
):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404)
    project.status = ProjectStatus(status)
    session.add(project)
    session.commit()
    return RedirectResponse(f"/projects/{project_id}", status_code=303)


@router.post("/projects/{project_id}/delete")
def delete_project(project_id: int, session: Session = Depends(get_session)):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404)
    session.delete(project)
    session.commit()
    return RedirectResponse("/", status_code=303)
