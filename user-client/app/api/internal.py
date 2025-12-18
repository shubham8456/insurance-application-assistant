from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Application
from app.schemas.applications import ApplicationRead, ApplicationUpdateFormState
from app.services.applications import update_application_form_state
from .deps import get_db

router = APIRouter(prefix="/internal/applications", tags=["internal-applications"])


@router.get("/{application_id}", response_model=ApplicationRead)
async def internal_get_application(
    application_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Application).where(Application.id == application_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return ApplicationRead.model_validate(app)


@router.patch("/{application_id}/form", response_model=ApplicationRead)
async def internal_patch_application_form_state(
    application_id: int,
    payload: ApplicationUpdateFormState,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Application).where(Application.id == application_id))
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    app = await update_application_form_state(db, app, payload.form_state)
    return ApplicationRead.model_validate(app)
