
from time import perf_counter
from statistics import mean, median

import ollama


MODEL = "qwen3:1.7b"

PROMPTS = [
    {
        "name": "Reply generation",
        "prompt": (
            "Draft a short professional reply to: "
            "Can you send the report today? "
            "Do not promise delivery."
        )
    },
    {
        "name": "Clarification",
        "prompt": (
            "The user wrote: Prepare slides maybe tomorrow. "
            "Ask one question to clarify the deadline."
        )
    },
    {
        "name": "Summarization",
        "prompt": (
            "Summarize these tasks in two sentences: "
            "Meeting in 15 minutes, report due today, "
            "review documentation next week."
        )
    }
]


def benchmark(client, case):

    start = perf_counter()

    response = client.chat(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": case["prompt"]
            }
        ],
        think=False,
        options={
            "temperature": 0.3,
            "num_ctx": 2048,
            "num_predict": 128
        }
    )

    elapsed = perf_counter() - start

    output = response.message.content or ""

    tokens = response.eval_count or 0

    generation_seconds = (
        (response.eval_duration or 0) / 1e9
    )

    tokens_per_second = (
        tokens / generation_seconds
        if generation_seconds > 0
        else 0
    )

    return {
        "name": case["name"],
        "output": output,
        "latency": elapsed,
        "tokens": tokens,
        "tokens_per_second": tokens_per_second,
        "valid": bool(output.strip())
    }


def main():

    client = ollama.Client(
        host="http://localhost:11434",
        timeout=120
    )

    results = []
    failures = 0

    print("\n=== DESKPILOT LLM BENCHMARK ===")
    print("Model:", MODEL)

    for run in range(2):

        for case in PROMPTS:

            print(
                f"\nRun {run + 1}: {case['name']}",
                flush=True
            )

            try:

                result = benchmark(client, case)

                results.append(result)

                print("Output:", result["output"])

                print(
                    f"Latency: "
                    f"{result['latency']:.2f} seconds"
                )

                print(
                    f"Generation speed: "
                    f"{result['tokens_per_second']:.2f} tokens/sec"
                )

                print("Generated tokens:", result["tokens"])
                print("Valid:", result["valid"])

            except Exception as error:

                failures += 1
                print("Benchmark failed:", error)

    if not results:

        print("No successful benchmark results.")
        return

    latencies = [r["latency"] for r in results]
    speeds = [r["tokens_per_second"] for r in results]

    print("\n=== PERFORMANCE REPORT ===")

    print("Attempted requests:", len(PROMPTS) * 2)
    print("Successful requests:", len(results))
    print("Failed requests:", failures)
    print("Nonempty responses:", sum(r["valid"] for r in results))

    print(f"Average latency: {mean(latencies):.2f} sec")
    print(f"Median latency: {median(latencies):.2f} sec")
    print(f"Maximum latency: {max(latencies):.2f} sec")
    print(f"Average generation speed: {mean(speeds):.2f} tokens/sec")


if __name__ == "__main__":
    main()
