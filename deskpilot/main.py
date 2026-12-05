
import sys

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.config import DATA_DIR
from deskpilot.agent.state import create_initial_state
from deskpilot.agent.graph import build_graph


CHECKPOINT_PATH = DATA_DIR / "operations_checkpoints.db"

CONFIG = {
    "configurable": {
        "thread_id": "deskpilot-main"
    },
    "recursion_limit": 1000
}


def display_result(result):

    print("\n=== WHAT MATTERS NOW ===")
    print(result["daily_summary"])

    print("\n=== WORKLOAD STATISTICS ===")

    for name, value in result["statistics"].items():
        print(f"{name.capitalize()}: {value}")

    print("\n=== PRIORITIZED ITEMS ===")

    for index, item in enumerate(
        result["prioritized_decisions"], 1
    ):

        print(f"\n--- PRIORITY {index} ---")
        print("Score:", item["priority_score"])
        print("Route:", item["route"])
        print("Summary:", item["summary"])

        if item["notification"]:
            print("Notification:", item["notification"])

        for reply in item["reply_candidates"]:
            print("Reply:", reply)

        for action in item["actions"]:
            print("Action:", action)


def collect_feedback(payload):

    print("\n=== CLARIFICATION REQUIRED ===")
    print("Note:", payload["content"])

    if payload.get("error"):
        print("Error:", payload["error"])

    for question in payload["questions"]:
        print("DeskPilot:", question)

    choice = input(
        "Resolve (y), skip (s), or exit (q): "
    ).strip().lower()

    if choice == "q":
        return None

    if choice == "s":
        return {"skip": True}

    if choice != "y":
        return None

    content = input(
        "Clarified task description: "
    ).strip()

    deadline = input(
        "Deadline (ISO format with timezone): "
    ).strip()

    return {
        "skip": False,
        "content": content,
        "deadline": deadline or None
    }


def main():

    print("\n=== DESKPILOT OPERATIONS AGENT ===")

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_PATH)
    ) as saver:

        graph = build_graph(checkpointer=saver)

        snapshot = graph.get_state(CONFIG)

        if snapshot.next:

            print("Found an unfinished workflow.")
            result = {
                "__interrupt__": [
                    item
                    for task in snapshot.tasks
                    for item in task.interrupts
                ]
            }

            if not result["__interrupt__"]:
                result = graph.invoke(
                    None,
                    config=CONFIG
                )

        else:

            print("Starting new workload analysis.")

            result = graph.invoke(
                create_initial_state(),
                config=CONFIG
            )

        while result.get("__interrupt__"):

            pending = result["__interrupt__"][0]

            feedback = collect_feedback(
                pending.value
            )

            if feedback is None:

                print(
                    "\nWorkflow suspended. "
                    "Run DeskPilot again to resume."
                )

                return

            result = graph.invoke(
                Command(resume=feedback),
                config=CONFIG
            )

        display_result(result)

        print("\n=== AGENT EXECUTION COMPLETE ===")


if __name__ == "__main__":
    main()
