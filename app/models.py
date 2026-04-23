from datetime import date, datetime
from enum import Enum
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    description: str = ""
    end_condition: str = ""
    status: ProjectStatus = Field(default=ProjectStatus.ACTIVE)
    start_date: date = Field(default_factory=date.today)
    target_date: Optional[date] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    milestones: list["Milestone"] = Relationship(
        back_populates="project",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class Milestone(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    title: str
    description: str = ""
    milestone_date: date = Field(default_factory=date.today)
    completed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    project: Optional[Project] = Relationship(back_populates="milestones")
