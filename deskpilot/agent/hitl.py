
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt


class ClarificationState(TypedDict):

    note: str
    question: str
    answer: str
    status: str


def analyze_note(state: ClarificationState):

    return {
        "question": "When do the slides need to be ready?",
        "status": "waiting_for_user"
    }


def request_user_input(state: ClarificationState):

    answer = interrupt({
        "note": state["note"],
        "question": state["question"]
    })

    return {
        "answer": answer,
        "status": "answered"
    }


def finalize_clarification(state: ClarificationState):

    return {
        "status": "completed"
    }


def build_clarification_graph(checkpointer):

    builder = StateGraph(ClarificationState)

    builder.add_node(
        "analyze_note", analyze_note
    )

    builder.add_node(
        "request_user_input", request_user_input
    )

    builder.add_node(
        "finalize_clarification",
        finalize_clarification
    )

    builder.add_edge(START, "analyze_note")

    builder.add_edge(
        "analyze_note", "request_user_input"
    )

    builder.add_edge(
        "request_user_input",
        "finalize_clarification"
    )

    builder.add_edge(
        "finalize_clarification", END
    )

    return builder.compile(
        checkpointer=checkpointer
    )
