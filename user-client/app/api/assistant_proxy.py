import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import User
from .deps import get_db, get_current_user


class AssistantProxyRequest(BaseModel):
    application_id: int
    message: str


router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/message")
async def send_message_to_assistant(
    payload: AssistantProxyRequest,
    # db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Minimal: just forward to smart-assistant with user & app context
    async with httpx.AsyncClient(
      base_url=f"http://{settings.smart_assistant_host}:{settings.smart_assistant_port}"
    ) as client:
        resp = await client.post(
            "/assistant/message",
            json={
                "application_id": payload.application_id,
                "user_id": current_user.id,
                "message": payload.message,
            },
            timeout=30.0,
        )
    if resp.status_code != status.HTTP_200_OK:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Assistant error")
    return resp.json()
