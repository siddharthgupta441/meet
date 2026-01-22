from pydantic import BaseModel
from typing import Optional


class ApprovalDecisionRequest(BaseModel):
    decision: str  # approved/rejected
    notes: Optional[str] = None
