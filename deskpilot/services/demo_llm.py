
import time

from deskpilot.services.llm import LLMService


def main():

    llm = LLMService()

    print("\n=== DESKPILOT LLM TEST ===")
    print("Model:", llm.model)
    print("Generating response...\n")

    start = time.perf_counter()

    response = llm.generate(
        prompt=(
            "My team meeting starts in 20 minutes. "
            "Suggest three things I should do now."
        ),
        system_prompt=(
            "You are DeskPilot, a personal operations "
            "assistant. Give concise, practical answers."
        )
    )

    elapsed = time.perf_counter() - start

    if response is None:
        print("ERROR: LLM connection failed.")
        return

    print("--- AI RESPONSE ---")
    print(response)

    print(f"\nInference time: {elapsed:.2f} seconds")
    print("LLM connection successful!")


if __name__ == "__main__":
    main()
