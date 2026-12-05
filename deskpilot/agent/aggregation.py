
from deskpilot.agent.state import DeskPilotState
from deskpilot.tools.prioritization import prioritize
from deskpilot.tools.language_tools import LanguageTools


def prioritize_decisions(state: DeskPilotState):

    decisions = prioritize(state["decisions"])

    statistics = {
        "processed": len(state["decisions"]),
        "pending": len(decisions),

        "urgent": sum(
            item["urgency"] == "high"
            for item in decisions
        ),

        "replies": sum(
            item["route"] == "generate_reply"
            for item in decisions
        ),

        "clarifications": sum(
            item["route"] == "ask_clarification"
            for item in decisions
        ),

        "notifications": sum(
            bool(item.get("notification"))
            for item in decisions
        )
    }

    return {
        "prioritized_decisions": decisions,
        "statistics": statistics,
        "logs": state["logs"] + [
            f"Prioritized {len(decisions)} decisions."
        ]
    }


def generate_daily_summary(state: DeskPilotState):

    decisions = state["prioritized_decisions"]

    if not decisions:
        summary = "No pending items require attention."

    else:
        tools = LanguageTools()
        summary = tools.summarize_workload(decisions)

    return {
        "daily_summary": summary,
        "logs": state["logs"] + [
            "Operational summary generated."
        ]
    }
