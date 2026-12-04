
from deskpilot.agent.state import create_initial_state
from deskpilot.agent.graph import build_graph


def main():

    graph = build_graph()

    result = graph.invoke(
        create_initial_state(),
        config={"recursion_limit": 1000}
    )

    print("\n=== DESKPILOT OPERATIONS AGENT ===")

    decisions = result["decisions"]

    for index, decision in enumerate(decisions, 1):

        print(f"\n--- ITEM {index} ---")

        print("Type:", decision["item_type"])
        print("Route:", decision["route"])
        print("Urgency:", decision["urgency"])
        print("Importance:", decision["importance"])
        print("Reason:", decision["reason"])
        print("Summary:", decision["summary"])

        if decision["notification"]:
            print(
                "NOTIFICATION:",
                decision["notification"]
            )

        if decision["reply_candidates"]:

            print("Reply candidates:")

            for reply in decision["reply_candidates"]:
                print("-", reply)

        if decision["actions"]:

            print("Suggested actions:")

            for action in decision["actions"]:
                print("-", action)

    print("\n=== EXECUTION SUMMARY ===")
    print("Processed items:", len(decisions))

    print("\nAll items processed successfully!")


if __name__ == "__main__":
    main()
