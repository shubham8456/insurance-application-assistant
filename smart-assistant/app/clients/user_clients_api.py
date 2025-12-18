import logging
from typing import Any

import httpx
from pydantic import BaseModel

from app.core.config import settings
from app.models.state import ApplicationFormState

logger = logging.getLogger(__name__)


class ApplicationResponse(BaseModel):
    id: int
    user_id: int | None = None
    insurance_type: str
    status: str
    form_state: dict[str, Any] = {}


class UserClientAPI:
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = base_url or settings.user_client_base_url

    def get_application(self, application_id: int) -> ApplicationResponse:
        # Internal, unauthenticated route for backend-to-backend calls
        url = f"{self.base_url}/internal/applications/{application_id}"
        resp = httpx.get(url, timeout=10.0)
        resp.raise_for_status()
        return ApplicationResponse.model_validate(resp.json())

    def patch_application_form_state(
        self, application_id: int, form_state: ApplicationFormState
    ) -> None:
        url = f"{self.base_url}/internal/applications/{application_id}/form"
        payload = {"form_state": form_state.model_dump()}
        resp = httpx.patch(url, json=payload, timeout=10.0)
        try:
            resp.raise_for_status()
        except Exception as exc:
            logger.error(
                "Failed to persist form_state for application %s: %s",
                application_id,
                exc,
            )


user_client_api = UserClientAPI()
