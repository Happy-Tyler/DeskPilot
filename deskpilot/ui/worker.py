
from PySide6.QtCore import QThread, Signal

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from deskpilot.config import DATA_DIR
from deskpilot.agent.graph import build_graph
from deskpilot.agent.state import create_initial_state


CHECKPOINT_PATH = DATA_DIR / "operations_checkpoints.db"

CONFIG = {
    "configurable": {
        "thread_id": "deskpilot-main"
    },
    "recursion_limit": 1000
}


class AgentWorker(QThread):

    result_ready = Signal(dict)
    clarification_required = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, feedback=None, parent=None):

        super().__init__(parent)

        self.feedback = feedback

    def run(self):

        try:

            with SqliteSaver.from_conn_string(
                str(CHECKPOINT_PATH)
            ) as saver:

                graph = build_graph(
                    checkpointer=saver
                )

                snapshot = graph.get_state(CONFIG)

                if self.feedback is not None:

                    result = graph.invoke(
                        Command(resume=self.feedback),
                        config=CONFIG
                    )

                elif snapshot.next:

                    pending = [
                        item
                        for task in snapshot.tasks
                        for item in task.interrupts
                    ]

                    if pending:

                        self.clarification_required.emit(
                            pending[0].value
                        )

                        return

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

                    self.clarification_required.emit(
                        interrupts[0].value
                    )

                else:

                    self.result_ready.emit(result)

        except Exception as error:

            self.error_occurred.emit(
                str(error)
            )
