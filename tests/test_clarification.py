
from deskpilot.tools.language_tools import LanguageTools


class MockLLM:

    def __init__(self, response):
        self.response = response

    def generate(self, prompt, system_prompt=None):
        return self.response


NOTE = {
    "content": "Prepare slides maybe tomorrow?"
}


def test_valid_clarification():

    tools = LanguageTools(
        MockLLM("What time tomorrow are the slides due?")
    )

    result = tools.generate_clarification(
        NOTE,
        ["Exact deadline"]
    )

    assert result == (
        "What time tomorrow are the slides due?"
    )


def test_missing_information_empty():

    tools = LanguageTools(MockLLM(None))

    result = tools.generate_clarification(
        NOTE,
        []
    )

    assert result is None


def test_deadline_fallback():

    tools = LanguageTools(MockLLM(None))

    result = tools.generate_clarification(
        NOTE,
        ["Exact deadline"]
    )

    assert result == (
        "When does this task need to be completed?"
    )


def test_invalid_model_output():

    tools = LanguageTools(
        MockLLM("The deadline is tomorrow.")
    )

    result = tools.generate_clarification(
        NOTE,
        ["Exact deadline"]
    )

    assert result.endswith("?")


def test_unclear_task_fallback():

    tools = LanguageTools(MockLLM(None))

    result = tools.generate_clarification(
        NOTE,
        ["Unclear task details"]
    )

    assert result == (
        "Could you clarify what needs to be done?"
    )
