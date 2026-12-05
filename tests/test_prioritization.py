
from deskpilot.tools.prioritization import (
    calculate_priority,
    prioritize
)

from deskpilot.tools.language_tools import LanguageTools


def test_priority_score():

    decision = {
        "urgency": "high",
        "importance": "high",
        "route": "notify_now"
    }

    assert calculate_priority(decision) == 370


def test_priority_order():

    low = {
        "urgency": "low",
        "importance": "low",
        "route": "summarize_later"
    }

    high = {
        "urgency": "high",
        "importance": "high",
        "route": "notify_now"
    }

    results = prioritize([low, high])

    assert results[0]["route"] == "notify_now"


def test_ignore_completed_items():

    decision = {
        "urgency": "low",
        "importance": "low",
        "route": "ignore"
    }

    assert prioritize([decision]) == []


def test_empty_decisions():

    assert prioritize([]) == []


class MockLLM:

    def __init__(self, response):
        self.response = response

    def generate(self, prompt, system_prompt=None):
        return self.response


def test_empty_summary():

    tools = LanguageTools(MockLLM(None))

    assert tools.summarize_workload([]) == (
        "No pending items require attention."
    )


def test_generated_summary():

    tools = LanguageTools(
        MockLLM("Prepare for the meeting.")
    )

    decisions = [{
        "route": "notify_now",
        "urgency": "high",
        "importance": "high",
        "summary": "Meeting soon"
    }]

    result = tools.summarize_workload(decisions)

    assert result == "Prepare for the meeting."


def test_summary_fallback():

    tools = LanguageTools(MockLLM(None))

    decisions = [{
        "route": "notify_now",
        "urgency": "high",
        "importance": "high",
        "summary": "Meeting soon"
    }]

    result = tools.summarize_workload(decisions)

    assert "Meeting soon" in result
