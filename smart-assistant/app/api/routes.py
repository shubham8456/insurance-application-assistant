from fastapi import APIRouter
from pydantic import BaseModel

from app.graph.builder import build_graph
from app.models.state import AssistantGraphState, ApplicationFormState

router = APIRouter()

graph = build_graph()


class AssistantMessageRequest(BaseModel):
    application_id: int
    user_id: int
    message: str


class AssistantMessageResponse(BaseModel):
    reply: str


@router.post("/assistant/message", response_model=AssistantMessageResponse)
def assistant_message(payload: AssistantMessageRequest):
    graph_state = {
        "state": AssistantGraphState(
            application_id=payload.application_id,
            user_id=payload.user_id,
            form_state=ApplicationFormState(),
        ),
        "user_message": payload.message,
        "assistant_message": None,
    }
    result = graph.invoke(graph_state)
    reply = result.get("assistant_message") or ""
    return AssistantMessageResponse(reply=reply)
