from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class InsuranceType(str, Enum):
    term = "term"
    health = "health"


class ApplicationStatus(str, Enum):
    new = "new"
    ongoing = "ongoing"
    completed = "completed"
    cancelled = "cancelled"


class ApplicationBase(BaseModel):
    insurance_type: InsuranceType


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationRead(ApplicationBase):
    id: int
    status: ApplicationStatus
    form_state: dict[str, Any] = Field(default_factory=dict)

    class Config:
        from_attributes = True


class ApplicationUpdateFormState(BaseModel):
    form_state: dict[str, Any]
