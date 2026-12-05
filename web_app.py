from deskpilot.ui.web_management import render_management

from deskpilot.ui.web_settings import render_settings

from deskpilot.ui.web_notifications import render_notifications

from deskpilot.services.web_agent import has_pending_workflow

from deskpilot.ui.web_clarification import render_clarification
import streamlit as st

from deskpilot.storage.database import Database
from deskpilot.services.web_agent import run_web_agent


st.set_page_config(
    page_title="DeskPilot",
    page_icon="🤖",
    layout="wide"
)


db = Database()


# Browser session state

if "agent_response" not in st.session_state:

    st.session_state.agent_response = None


def execute_agent(feedback=None):

    try:

        with st.spinner(
            "DeskPilot is analyzing your workload..."
        ):

            st.session_state.agent_response = (
                run_web_agent(feedback)
            )

        return True

    except Exception as error:

        st.error(f"Agent error: {error}")

        return False


# Application header

st.title("🤖 DeskPilot")

st.caption("Your personal AI operations assistant")


# Sidebar

with st.sidebar:

    st.header("DeskPilot")

    st.success("Web application online")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Notes",
            "Messages",
            "Events",
            "Settings"
        ]
    )

    st.divider()

    st.caption("Version 0.1.0")

    st.caption("AI engine: Ollama + LangGraph")

    if st.button("Refresh Data"):

        st.rerun()


# Retrieve database information

notes = [
    note for note in db.get_notes()
    if not note.completed
]

messages = [
    message for message in db.get_messages()
    if message.unread and not message.completed
]

events = [
    event for event in db.get_events()
    if not event.completed
]


# Dashboard

if page == "Dashboard":

    st.header("Operations Dashboard")

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("Active Notes", len(notes))
    col2.metric("Unread Messages", len(messages))
    col3.metric("Active Events", len(events))

    st.divider()

    if st.button(
        "Run AI Agent",
        type="primary"
    ):

        execute_agent()

    response = st.session_state.agent_response

    st.subheader("What Matters Now")

    if response is None:

        st.info(
            "Click Run AI Agent to analyze your workload."
        )

    
    elif response["status"] == "interrupted":

        clarification = response["clarification"]

        feedback = render_clarification(
            clarification
        )

        if feedback is not None:

            if execute_agent(feedback):

                st.rerun()

        st.caption(
            "Your workflow is saved in SQLite. "
            "You can return later and resume."
        )

    elif response["status"] == "completed":

        result = response["result"]

        st.success("Agent analysis completed.")

        st.text(
            result.get("daily_summary")
            or "No summary available."
        )

        stats = result.get("statistics", {})

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Urgent",
            stats.get("urgent", 0)
        )

        c2.metric(
            "Pending",
            stats.get("pending", 0)
        )

        c3.metric(
            "Clarifications",
            stats.get("clarifications", 0)
        )

        st.divider()

        st.subheader("Prioritized Decisions")

        decisions = result.get(
            "prioritized_decisions", []
        )

        if not decisions:

            st.info("No pending items.")

        for index, item in enumerate(decisions, 1):

            score = item.get(
                "priority_score", 0
            )

            route = item["route"]

            with st.expander(
                f"#{index} | {route} | Score: {score}"
            ):

                st.text(
                    item.get("summary") or ""
                )

                st.write(
                    "Urgency:",
                    item.get("urgency")
                )

                st.write(
                    "Importance:",
                    item.get("importance")
                )

                st.text(
                    item.get("reason") or ""
                )

                if item.get("notification"):

                    st.warning(
                        item["notification"]
                    )

                if item.get("reply_candidates"):

                    st.markdown("**Reply Candidates**")

                    for reply in item["reply_candidates"]:

                        st.code(
                            reply,
                            language=None
                        )

                if item.get("actions"):

                    st.markdown("**Suggested Actions**")

                    for action in item["actions"]:

                        st.text(action)

    st.divider()

    st.subheader("Active Notes")

    for note in notes:

        with st.container(border=True):

            st.text(note.content)

            if note.deadline:

                st.caption(
                    f"Deadline: {note.deadline}"
                )


# Notes page

elif page in ("Notes", "Messages", "Events"):

    item_types = {
        "Notes": "note",
        "Messages": "message",
        "Events": "event"
    }

    if has_pending_workflow():

        st.warning(
            "An agent workflow is currently suspended. "
            "Return to the Dashboard and resolve "
            "or skip the pending clarification "
            "before editing records."
        )

    else:

        render_management(
            item_types[page]
        )


# Messages page

elif page == "Messages":

    st.header("Unread Messages")

    if not messages:

        st.info("No unread messages.")

    for message in messages:

        with st.container(border=True):

            st.text(message.subject)

            st.text(f"From: {message.sender}")

            st.text(message.content)


# Events page

elif page == "Events":

    st.header("Calendar Events")

    if not events:

        st.info("No active events.")

    for event in events:

        with st.container(border=True):

            st.text(event.title)

            st.write(
                f"Start: {event.start_time}"
            )

            if event.description:

                st.text(event.description)

elif page == "Settings":
    render_settings()