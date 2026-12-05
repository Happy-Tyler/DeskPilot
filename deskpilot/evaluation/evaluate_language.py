
from time import perf_counter

from deskpilot.tools.language_tools import LanguageTools


def main():

    tools = LanguageTools()

    print("\n=== LANGUAGE TOOLS EVALUATION ===")

    # Reply generation

    start = perf_counter()

    replies = tools.draft_reply({
        "sender": "Alex",
        "subject": "Report",
        "content": "Can you send the report today?"
    })

    print("\n--- REPLY GENERATION ---")

    for reply in replies:
        print("-", reply)

    print("Reply count:", len(replies))
    print(f"Latency: {perf_counter() - start:.2f} sec")

    # Clarification

    start = perf_counter()

    question = tools.generate_clarification(
        {"content": "Prepare slides maybe tomorrow?"},
        ["Exact deadline"]
    )

    print("\n--- CLARIFICATION ---")
    print(question)
    print(f"Latency: {perf_counter() - start:.2f} sec")

    # Workload summary

    start = perf_counter()

    summary = tools.summarize_workload([
        {
            "route": "notify_now",
            "urgency": "high",
            "importance": "high",
            "summary": "Team meeting starts in 15 minutes.",
            "notification": "Upcoming team meeting"
        },
        {
            "route": "generate_reply",
            "urgency": "medium",
            "importance": "high",
            "summary": "Alex requested a report."
        },
        {
            "route": "suggest_action",
            "urgency": "low",
            "importance": "medium",
            "summary": "Review project documentation."
        }
    ])

    print("\n--- WORKLOAD SUMMARY ---")
    print(summary)
    print(f"Latency: {perf_counter() - start:.2f} sec")

    print("\n=== EVALUATION COMPLETE ===")


if __name__ == "__main__":
    main()
