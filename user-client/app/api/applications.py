from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Application, InsuranceType, ApplicationStatus, User
from app.schemas.applications import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationUpdateFormState,
)
from app.services.applications import (
    create_application,
    get_user_applications,
    get_application,
    update_application_form_state,
)
from .deps import get_db, get_current_user

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/", response_model=ApplicationRead)
async def create_new_application(
    payload: ApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = await create_application(db, current_user.id, InsuranceType(payload.insurance_type.value))
    return ApplicationRead.model_validate(app)


@router.get("/", response_model=list[ApplicationRead])
async def list_my_applications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    apps = await get_user_applications(db, current_user.id)
    return [ApplicationRead.model_validate(a) for a in apps]


@router.get("/{application_id}", response_model=ApplicationRead)
async def get_application_detail(
    application_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = await get_application(db, application_id, current_user.id)
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return ApplicationRead.model_validate(app)


@router.patch("/{application_id}/form", response_model=ApplicationRead)
async def patch_application_form_state(
    application_id: int,
    payload: ApplicationUpdateFormState,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = await get_application(db, application_id, current_user.id)
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    if app.status in {ApplicationStatus.completed, ApplicationStatus.cancelled}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Application not editable")
    app = await update_application_form_state(db, app, payload.form_state)
    return ApplicationRead.model_validate(app)
