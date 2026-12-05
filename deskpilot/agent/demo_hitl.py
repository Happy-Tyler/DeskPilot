
import sys

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.config import DATA_DIR
from deskpilot.agent.hitl import build_clarification_graph


CHECKPOINT_PATH = DATA_DIR / "checkpoints.db"

CONFIG = {
    "configurable": {
        "thread_id": "deskpilot-clarification-001"
    }
}


def main():

    with SqliteSaver.from_conn_string(
        str(CHECKPOINT_PATH)
    ) as checkpointer:

        graph = build_clarification_graph(
            checkpointer
        )

        mode = (
            sys.argv[1]
            if len(sys.argv) > 1
            else "start"
        )

        snapshot = graph.get_state(CONFIG)

        if mode == "start":

            if snapshot.next:
                print("A workflow is already pending.")
                print("Use resume instead.")
                return

            result = graph.invoke(
                {
                    "note": "Prepare slides maybe tomorrow?",
                    "question": "",
                    "answer": "",
                    "status": "started"
                },
                config=CONFIG
            )

            print("\n=== WORKFLOW INTERRUPTED ===")

            for item in result.get("__interrupt__", []):

                print("Note:", item.value["note"])
                print("DeskPilot:", item.value["question"])

            print("\nExecution state saved.")

        elif mode == "resume":

            if not snapshot.next:
                print("No suspended workflow found.")
                return

            print("\n=== RESUMING WORKFLOW ===")
            print("Question:", snapshot.values["question"])

            answer = input(
                "Your answer: "
            ).strip()

            if not answer:
                print("Answer cannot be empty.")
                return

            result = graph.invoke(
                Command(resume=answer),
                config=CONFIG
            )

            print("\n=== FINAL STATE ===")

            for key, value in result.items():
                print(f"{key}: {value}")

        else:

            print("Use start or resume.")


if __name__ == "__main__":
    main()
