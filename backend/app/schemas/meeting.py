from pydantic import BaseModel
from datetime import datetime


class MeetingCreateRequest(BaseModel):
    title: str
    meeting_date: datetime


class MeetingResponse(BaseModel):
    id: str
    title: str
    meeting_date: datetime
    status: str
