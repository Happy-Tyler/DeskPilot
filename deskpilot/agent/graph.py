
from langgraph.graph import StateGraph, START, END

from deskpilot.agent.state import DeskPilotState

from deskpilot.agent.nodes import (
    ingest_data,
    prepare_items,
    select_item,
    classify_item,
    score_urgency,
    detect_missing_info
)

from deskpilot.agent.routing import (
    decide_route,
    get_route
)

from deskpilot.agent.outputs import (
    notify_now,
    summarize_later,
    generate_reply,
    ask_clarification,
    suggest_action,
    ignore,
    finalize_output
)


def has_item(state: DeskPilotState):

    if state["active_item"] is None:
        return "empty"

    return "process"


def build_graph():

    builder = StateGraph(DeskPilotState)

    processing_nodes = {
        "ingest_data": ingest_data,
        "prepare_items": prepare_items,
        "select_item": select_item,
        "classify_item": classify_item,
        "score_urgency": score_urgency,
        "detect_missing_info": detect_missing_info,
        "decide_route": decide_route,
        "finalize_output": finalize_output
    }

    output_nodes = {
        "notify_now": notify_now,
        "summarize_later": summarize_later,
        "generate_reply": generate_reply,
        "ask_clarification": ask_clarification,
        "suggest_action": suggest_action,
        "ignore": ignore
    }

    for name, function in processing_nodes.items():
        builder.add_node(name, function)

    for name, function in output_nodes.items():
        builder.add_node(name, function)

    builder.add_edge(START, "ingest_data")
    builder.add_edge("ingest_data", "prepare_items")
    builder.add_edge("prepare_items", "select_item")

    builder.add_conditional_edges(
        "select_item",
        has_item,
        {
            "process": "classify_item",
            "empty": END
        }
    )

    builder.add_edge(
        "classify_item", "score_urgency"
    )

    builder.add_edge(
        "score_urgency", "detect_missing_info"
    )

    builder.add_edge(
        "detect_missing_info", "decide_route"
    )

    builder.add_conditional_edges(
        "decide_route",
        get_route,
        {
            name: name
            for name in output_nodes
        }
    )

    for name in output_nodes:
        builder.add_edge(
            name, "finalize_output"
        )

    builder.add_edge(
        "finalize_output", "select_item"
    )

    return builder.compile()
