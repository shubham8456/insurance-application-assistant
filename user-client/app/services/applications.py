from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Application, ApplicationStatus, InsuranceType


async def create_application(session: AsyncSession, user_id: int, insurance_type: InsuranceType) -> Application:
    app = Application(user_id=user_id, insurance_type=insurance_type, status=ApplicationStatus.new)
    session.add(app)
    await session.commit()
    await session.refresh(app)
    return app


async def get_user_applications(session: AsyncSession, user_id: int) -> list[Application]:
    result = await session.execute(
        select(Application).where(Application.user_id == user_id).order_by(Application.created_at.desc())
    )
    return list(result.scalars().all())


async def get_application(session: AsyncSession, app_id: int, user_id: int) -> Application | None:
    result = await session.execute(
        select(Application).where(Application.id == app_id, Application.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_application_form_state(
    session: AsyncSession, application: Application, form_state: dict[str, Any]
) -> Application:
    application.form_state = form_state
    await session.commit()
    await session.refresh(application)
    return application
