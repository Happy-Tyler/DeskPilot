
from datetime import datetime, timedelta, timezone

import streamlit as st


def render_clarification(payload):

    st.warning("Human input required")

    st.markdown("**Original note**")

    st.text(payload["content"])

    st.markdown("**DeskPilot's question**")

    for question in payload.get("questions", []):
        st.text(question)

    if payload.get("error"):
        st.error(payload["error"])

    now = datetime.now(timezone.utc)

    tomorrow = now + timedelta(days=1)

    item_id = payload["item_id"]

    with st.form(f"clarification_{item_id}"):

        content = st.text_area(
            "Clarified task description",
            value=payload["content"]
        )

        use_deadline = st.checkbox(
            "Set a deadline",
            value="Exact deadline" in payload.get(
                "missing_info", []
            )
        )

        deadline_date = st.date_input(
            "Deadline date",
            value=tomorrow.date()
        )

        deadline_time = st.time_input(
            "Deadline time",
            value=tomorrow.time().replace(
                second=0,
                microsecond=0
            )
        )

        st.caption("All deadline times use UTC.")

        resolve = st.form_submit_button(
            "Resolve and Resume",
            type="primary"
        )

        skip = st.form_submit_button(
            "Skip Clarification"
        )

    if skip:
        return {"skip": True}

    if resolve:

        content = content.strip()

        if not content:

            st.error("Task description is required.")

            return None

        deadline = None

        if use_deadline:

            deadline = datetime.combine(
                deadline_date,
                deadline_time,
                tzinfo=timezone.utc
            )

            if deadline <= now:

                st.error(
                    "Deadline must be in the future."
                )

                return None

            deadline = deadline.isoformat()

        return {
            "skip": False,
            "content": content,
            "deadline": deadline
        }

    return None
