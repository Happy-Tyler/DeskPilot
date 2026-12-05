
from deskpilot.services.clarification import (
    ClarificationService
)


def handle_clarifications(result):

    service = ClarificationService()

    updated_count = 0

    for decision in result["prioritized_decisions"]:

        if decision["route"] != "ask_clarification":
            continue

        if decision["item_type"] != "note":
            continue

        print("\n=== CLARIFICATION REQUIRED ===")

        note = service.get_note(
            decision["item_id"]
        )

        if note is None:
            continue

        print("Original note:", note.content)

        for question in decision["actions"]:
            print("DeskPilot:", question)

        choice = input(
            "\nResolve this note? (y/n): "
        ).strip().lower()

        if choice != "y":
            continue

        content = input(
            "Enter clarified task description: "
        ).strip()

        print(
            "Enter deadline using ISO format "
            "with timezone."
        )

        print(
            "Example: YYYY-MM-DDT10:00:00-05:00"
        )

        deadline = input(
            "Deadline (blank to keep existing): "
        ).strip()

        try:

            updated_note = service.resolve_note(
                note_id=note.id,
                clarified_content=content,
                deadline=deadline or None
            )

            print("\nNote updated successfully!")
            print("Task:", updated_note.content)
            print("Deadline:", updated_note.deadline)

            updated_count += 1

        except ValueError as error:

            print("Update rejected:", error)

    return updated_count

