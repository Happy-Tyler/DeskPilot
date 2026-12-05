
PRIORITY_SCORES = {
    "high": 3,
    "medium": 2,
    "low": 1
}

ROUTE_SCORES = {
    "notify_now": 40,
    "generate_reply": 30,
    "ask_clarification": 20,
    "suggest_action": 10,
    "summarize_later": 0,
    "ignore": -100
}


def calculate_priority(decision):

    urgency = PRIORITY_SCORES.get(
        decision.get("urgency"), 0
    )

    importance = PRIORITY_SCORES.get(
        decision.get("importance"), 0
    )

    route = ROUTE_SCORES.get(
        decision.get("route"), 0
    )

    return urgency * 100 + importance * 10 + route


def prioritize(decisions):

    results = []

    for decision in decisions:

        if decision["route"] == "ignore":
            continue

        item = decision.copy()

        item["priority_score"] = calculate_priority(decision)

        results.append(item)

    return sorted(
        results,
        key=lambda item: item["priority_score"],
        reverse=True
    )
