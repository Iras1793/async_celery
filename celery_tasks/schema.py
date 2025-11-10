from pydantic import BaseModel
from typing import Optional
from enum import StrEnum

class TaskStatus(StrEnum):
    PENDING = "PENDING"
    STARTED = "STARTED"
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"

class TaskCreate(BaseModel):
    payload: str

class TaskResponse(BaseModel):
    id: int
    celery_id: str
    status: TaskStatus
    result: Optional[str]
    created_at: str
    updated_at: str
