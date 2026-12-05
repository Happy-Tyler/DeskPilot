
EVALUATION_DATASET = [

    # Notes

    {
        "type": "note",
        "content": "Finish the urgent report today.",
        "expected_route": "ask_clarification"
    },
    {
        "type": "note",
        "content": "Review Python documentation.",
        "expected_route": "suggest_action"
    },
    {
        "type": "note",
        "content": "Prepare slides maybe tomorrow?",
        "expected_route": "ask_clarification"
    },
    {
        "type": "note",
        "content": "Contact the client sometime.",
        "expected_route": "ask_clarification"
    },
    {
        "type": "note",
        "content": "Organize project documents.",
        "expected_route": "suggest_action"
    },
    {
        "type": "note",
        "content": "Read the engineering handbook.",
        "expected_route": "suggest_action"
    },

    # Messages

    {
        "type": "message",
        "content": "Can you send the report today?",
        "expected_route": "generate_reply"
    },
    {
        "type": "message",
        "content": "Please review the proposal.",
        "expected_route": "generate_reply"
    },
    {
        "type": "message",
        "content": "Weekly company newsletter.",
        "expected_route": "summarize_later"
    },
    {
        "type": "message",
        "content": "Could you confirm your availability?",
        "expected_route": "generate_reply"
    },
    {
        "type": "message",
        "content": "Emergency system outage.",
        "expected_route": "notify_now"
    },
    {
        "type": "message",
        "content": "The company handbook has been updated.",
        "expected_route": "summarize_later"
    },

    # Events

    {
        "type": "event",
        "content": "Team meeting",
        "minutes_until": 15,
        "expected_route": "notify_now"
    },
    {
        "type": "event",
        "content": "Project discussion",
        "minutes_until": 45,
        "expected_route": "summarize_later"
    },
    {
        "type": "event",
        "content": "Client presentation",
        "minutes_until": 5,
        "expected_route": "notify_now"
    }
]
