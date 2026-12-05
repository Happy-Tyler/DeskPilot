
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

from deskpilot.agent.aggregation import (
    prioritize_decisions,
    generate_daily_summary
)

from deskpilot.agent.hitl_nodes import (
    should_request_feedback,
    request_feedback,
    apply_feedback,
    feedback_route
)


def has_item(state: DeskPilotState):

    if state["active_item"] is None:
        return "empty"

    return "process"


def build_graph(checkpointer=None):

    builder = StateGraph(DeskPilotState)

    processing_nodes = {
        "ingest_data": ingest_data,
        "prepare_items": prepare_items,
        "select_item": select_item,
        "classify_item": classify_item,
        "score_urgency": score_urgency,
        "detect_missing_info": detect_missing_info,
        "decide_route": decide_route,
        "finalize_output": finalize_output,
        "prioritize_decisions": prioritize_decisions,
        "generate_daily_summary": generate_daily_summary,
        "request_feedback": request_feedback,
        "apply_feedback": apply_feedback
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
            "empty": "prioritize_decisions"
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
        {name: name for name in output_nodes}
    )

    for name in output_nodes:

        if name != "ask_clarification":
            builder.add_edge(name, "finalize_output")

    builder.add_conditional_edges(
        "ask_clarification",
        should_request_feedback,
        {
            "request_feedback": "request_feedback",
            "finalize": "finalize_output"
        }
    )

    builder.add_edge(
        "request_feedback", "apply_feedback"
    )

    builder.add_conditional_edges(
        "apply_feedback",
        feedback_route,
        {
            "reanalyze": "score_urgency",
            "finalize": "finalize_output",
            "retry": "request_feedback"
        }
    )

    builder.add_edge(
        "finalize_output", "select_item"
    )

    builder.add_edge(
        "prioritize_decisions",
        "generate_daily_summary"
    )

    builder.add_edge(
        "generate_daily_summary", END
    )

    return builder.compile(
        checkpointer=checkpointer
    )
