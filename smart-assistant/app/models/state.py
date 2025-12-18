from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field, EmailStr


class SlotState(str, Enum):
    unfilled = "unfilled"
    filled = "filled"
    invalid = "invalid"
    skipped = "skipped"
    revalidate_required = "revalidate_required"


class InsuranceType(str, Enum):
    term = "term"
    health = "health"


class TermInsuranceState(BaseModel):
    annual_income: int | None = None
    annual_income_state: SlotState = SlotState.unfilled

    smoker: bool | None = None
    smoker_state: SlotState = SlotState.unfilled

    sum_assured: int | None = None
    sum_assured_state: SlotState = SlotState.unfilled

    policy_term: int | None = None
    policy_term_state: SlotState = SlotState.unfilled

    medical_test_required: bool | None = None
    medical_test_required_state: SlotState = SlotState.unfilled


class HealthInsuranceState(BaseModel):
    coverage_members: list[str] = Field(default_factory=list)
    coverage_members_state: SlotState = SlotState.unfilled

    member_ages: dict[str, int] = Field(default_factory=dict)
    member_ages_state: SlotState = SlotState.unfilled

    pre_existing_conditions: list[str] = Field(default_factory=list)
    pre_existing_conditions_state: SlotState = SlotState.unfilled

    sum_insured: int | None = None
    sum_insured_state: SlotState = SlotState.unfilled

    room_rent_limit: str | None = None
    room_rent_limit_state: SlotState = SlotState.unfilled


class CommonFormState(BaseModel):
    insurance_type: InsuranceType | None = None
    insurance_type_state: SlotState = SlotState.unfilled

    applicant_name: str | None = None
    applicant_name_state: SlotState = SlotState.unfilled

    applicant_email: EmailStr | None = None
    applicant_email_state: SlotState = SlotState.unfilled

    age: int | None = None
    age_state: SlotState = SlotState.unfilled

    nominee_name: str | None = None
    nominee_name_state: SlotState = SlotState.unfilled

    nominee_relationship: str | None = None
    nominee_relationship_state: SlotState = SlotState.unfilled


class ApplicationFormState(BaseModel):
    common: CommonFormState = Field(default_factory=CommonFormState)
    term: TermInsuranceState = Field(default_factory=TermInsuranceState)
    health: HealthInsuranceState = Field(default_factory=HealthInsuranceState)


class AssistantGraphState(BaseModel):
    application_id: int
    user_id: int
    form_state: ApplicationFormState = Field(default_factory=ApplicationFormState)
    last_asked_slot: str | None = None
    language: str = "en"
    retries: dict[str, int] = Field(default_factory=dict)
    conversation_summary: str = ""
