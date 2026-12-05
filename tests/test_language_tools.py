
from deskpilot.tools.language_tools import LanguageTools


class MockLLM:

    def __init__(self, response):
        self.response = response

    def generate(self, prompt, system_prompt=None):
        return self.response


MESSAGE = {
    "sender": "Alex",
    "subject": "Report",
    "content": "Can you send the report today?"
}


def test_valid_replies():

    llm = MockLLM(
        '["Thanks, Alex.", '
        '"What time is the deadline?", '
        '"Let me check the details."]'
    )

    tools = LanguageTools(llm)

    replies = tools.draft_reply(MESSAGE)

    assert len(replies) == 3
    assert replies[0] == "Thanks, Alex."


def test_invalid_json():

    llm = MockLLM("Invalid JSON response")

    tools = LanguageTools(llm)

    replies = tools.draft_reply(MESSAGE)

    assert len(replies) == 3
    assert replies[0] == "Thanks for your message."


def test_llm_unavailable():

    llm = MockLLM(None)

    tools = LanguageTools(llm)

    assert len(tools.draft_reply(MESSAGE)) == 3


def test_invalid_reply_count():

    llm = MockLLM('["Only one reply"]')

    tools = LanguageTools(llm)

    assert len(tools.draft_reply(MESSAGE)) == 3


def test_invalid_reply_type():

    llm = MockLLM('[1, 2, 3]')

    tools = LanguageTools(llm)

    replies = tools.draft_reply(MESSAGE)

    assert all(
        isinstance(reply, str)
        for reply in replies
    )


def test_empty_reply():

    llm = MockLLM('["", "Reply two", "Reply three"]')

    tools = LanguageTools(llm)

    replies = tools.draft_reply(MESSAGE)

    assert all(reply.strip() for reply in replies)
