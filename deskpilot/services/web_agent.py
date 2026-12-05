
from threading import Lock

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.config import DATA_DIR
from deskpilot.agent.graph import build_graph
from deskpilot.agent.state import create_initial_state


CHECKPOINT_PATH = DATA_DIR / "web_checkpoints.db"

CONFIG = {
    "configurable": {
        "thread_id": "deskpilot-web"
    },
    "recursion_limit": 1000
}


RUN_LOCK = Lock()


def run_web_agent(feedback=None):

    with RUN_LOCK:

        with SqliteSaver.from_conn_string(
            str(CHECKPOINT_PATH)
        ) as saver:

            graph = build_graph(
                checkpointer=saver
            )

            snapshot = graph.get_state(CONFIG)

            pending = [
                item
                for task in snapshot.tasks
                for item in task.interrupts
            ]

            if feedback is not None:

                if not pending:
                    raise ValueError(
                        "No pending clarification."
                    )

                result = graph.invoke(
                    Command(resume=feedback),
                    config=CONFIG
                )

            elif pending:

                return {
                    "status": "interrupted",
                    "clarification": pending[0].value
                }

            elif snapshot.next:

                result = graph.invoke(
                    None,
                    config=CONFIG
                )

            else:

                result = graph.invoke(
                    create_initial_state(),
                    config=CONFIG
                )

            interrupts = result.get(
                "__interrupt__", []
            )

            if interrupts:

                return {
                    "status": "interrupted",
                    "clarification": interrupts[0].value
                }

            return {
                "status": "completed",
                "result": result
            }

def has_pending_workflow():

    with RUN_LOCK:

        with SqliteSaver.from_conn_string(
            str(CHECKPOINT_PATH)
        ) as saver:

            graph = build_graph(
                checkpointer=saver
            )

            snapshot = graph.get_state(CONFIG)

            return bool(snapshot.next)
