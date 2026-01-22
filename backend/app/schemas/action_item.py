from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class ActionItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    owner_email: Optional[str] = None
    due_date: Optional[date] = None
    priority: str = Field(default="medium")
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.0)
    evidence_excerpt: Optional[str] = None


class ActionItemResponse(BaseModel):
    id: str
    title: str
    status: str
    owner_email: Optional[str] = None
    due_date: Optional[date] = None
    priority: str
