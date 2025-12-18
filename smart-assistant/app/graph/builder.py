from typing import TypedDict, Any

from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, END

from app.core.config import settings
from app.models.state import AssistantGraphState, SlotState
from app.graph.prompts import FORM_ASSISTANT_SYSTEM_PROMPT
from app.services.assistant import (
    fetch_application_form_state,
    persist_application_form_state,
)
from pydantic import BaseModel


class GraphState(TypedDict):
    state: AssistantGraphState
    user_message: str
    assistant_message: str | None


def build_graph():
    llm = ChatOllama(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model_name,
        temperature=0.2,
    )

    def load_state_node(graph_state: GraphState) -> GraphState:
        # Load latest DB form_state into graph_state.state.form_state
        app_state = fetch_application_form_state(
            graph_state["state"].application_id,
            graph_state["state"].user_id,
        )
        graph_state["state"].form_state = app_state
        return graph_state

    class LLMOutput(BaseModel):
        updated_slots: dict[str, Any]
        updated_slot_states: dict[str, SlotState]
        next_question: str | None = None
        clarification_needed: bool = False
        explanation: str | None = None

    def llm_step_node(graph_state: GraphState) -> GraphState:
        state = graph_state["state"]

        # Build compact representation of current slots
        form_snapshot = state.form_state.model_dump()

        messages = [
            ("system", FORM_ASSISTANT_SYSTEM_PROMPT),
            ("user", f"Current form state: {form_snapshot}"),
            ("user", f"User message: {graph_state['user_message']}"),
        ]
        structured_llm = llm.with_structured_output(LLMOutput)
        result: LLMOutput = structured_llm.invoke(messages)  # type: ignore

        # Apply updates
        for path, value in result.updated_slots.items():
            parts = path.split(".")
            target = state.form_state
            for p in parts[:-1]:
                target = getattr(target, p)
            setattr(target, parts[-1], value)

        for path, status in result.updated_slot_states.items():
            parts = path.split(".")
            # e.g., common.age_state
            target = state.form_state
            for p in parts[:-1]:
                target = getattr(target, p)
            setattr(target, parts[-1], status)

        # simple selection of last_asked_slot from next_question context can be done later
        graph_state["assistant_message"] = (
            result.explanation + "\n" + result.next_question
            if result.explanation and result.next_question
            else result.next_question or result.explanation or ""
        )

        # Persist form_state
        persist_application_form_state(
            state.application_id,
            state.user_id,
            state.form_state,
        )

        return graph_state

    def decide_next_node(graph_state: GraphState) -> str:
        # For now, always end after one step; frontend will call again per turn
        return END

    workflow = StateGraph(GraphState)
    workflow.add_node("load_state", load_state_node)
    workflow.add_node("llm_step", llm_step_node)

    workflow.set_entry_point("load_state")
    workflow.add_edge("load_state", "llm_step")
    workflow.add_edge("llm_step", END)

    return workflow.compile()
