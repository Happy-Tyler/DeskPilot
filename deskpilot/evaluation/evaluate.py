
from datetime import datetime, timedelta, timezone
from time import perf_counter

from deskpilot.models.items import (
    Note, Message, Event, ItemType
)

from deskpilot.agent.state import create_initial_state

from deskpilot.agent.nodes import (
    classify_item,
    score_urgency,
    detect_missing_info
)

from deskpilot.agent.routing import decide_route

from deskpilot.evaluation.dataset import (
    EVALUATION_DATASET
)


def evaluate_case(case):

    now = datetime.now(timezone.utc)

    item_type = case["type"]

    if item_type == "note":

        item = Note(
            content=case["content"]
        )

    elif item_type == "message":

        item = Message(
            sender="Evaluation Sender",
            subject="Evaluation Message",
            content=case["content"]
        )

    else:

        item = Event(
            title=case["content"],
            start_time=now + timedelta(
                minutes=case["minutes_until"]
            )
        )

    state = create_initial_state()

    state["active_item"] = item.model_dump(
        mode="json"
    )

    state["item_type"] = ItemType(item_type)

    state["current_time"] = now.isoformat()

    start = perf_counter()

    for node in [
        classify_item,
        score_urgency,
        detect_missing_info,
        decide_route
    ]:

        state.update(node(state))

    elapsed = (
        perf_counter() - start
    ) * 1000

    route = state["route"]

    actual = (
        route.value
        if hasattr(route, "value")
        else str(route)
    )

    expected = case["expected_route"]

    return {
        "content": case["content"],
        "expected": expected,
        "actual": actual,
        "passed": actual == expected,
        "latency_ms": elapsed
    }


def main():

    print("\n=== DESKPILOT AGENT EVALUATION ===")

    results = []

    for index, case in enumerate(
        EVALUATION_DATASET, 1
    ):

        result = evaluate_case(case)

        results.append(result)

        status = (
            "PASS" if result["passed"]
            else "FAIL"
        )

        print(f"\nCase {index}: {status}")

        print("Input:", result["content"])
        print("Expected:", result["expected"])
        print("Actual:", result["actual"])

        print(
            f"Latency: "
            f"{result['latency_ms']:.3f} ms"
        )

    total = len(results)

    passed = sum(
        result["passed"]
        for result in results
    )

    failed = total - passed

    accuracy = passed / total * 100

    average_latency = sum(
        result["latency_ms"]
        for result in results
    ) / total

    print("\n=== EVALUATION REPORT ===")

    print("Total cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print(f"Accuracy: {accuracy:.2f}%")

    print(
        f"Average routing latency: "
        f"{average_latency:.3f} ms"
    )


if __name__ == "__main__":
    main()
