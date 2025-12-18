import logging
from typing import Any

import httpx
from pydantic import BaseModel

from app.core.config import settings
from app.models.state import ApplicationFormState
# from app.clients.user_client_api import user_client_api

logger = logging.getLogger(__name__)


def fetch_application_form_state(application_id: int, user_id: int) -> ApplicationFormState:
    # For POC: call user-client's internal API that returns application with form_state
    url = f"{settings.user_client_base_url}/internal/applications/{application_id}"
    # Assume user-client exposes a simple internal route without auth for internal network.
    # You can tighten this later.
    resp = httpx.get(url, timeout=10.0)
    resp.raise_for_status()
    data = resp.json()
    form_state_dict = data.get("form_state", {}) or {}
    return ApplicationFormState.model_validate(form_state_dict)


def persist_application_form_state(
    application_id: int,
    user_id: int,
    form_state: ApplicationFormState,
) -> None:
    url = f"{settings.user_client_base_url}/internal/applications/{application_id}/form"
    payload = {"form_state": form_state.model_dump()}
    resp = httpx.patch(url, json=payload, timeout=10.0)
    try:
        resp.raise_for_status()
    except Exception as exc:
        logger.error("Failed to persist form_state for application %s: %s", application_id, exc)



# def fetch_application_form_state(application_id: int, user_id: int) -> ApplicationFormState:
#     app = user_client_api.get_application(application_id)
#     return ApplicationFormState.model_validate(app.form_state or {})


# def persist_application_form_state(
#     application_id: int,
#     user_id: int,
#     form_state: ApplicationFormState,
# ) -> None:
#     user_client_api.patch_application_form_state(application_id, form_state)
