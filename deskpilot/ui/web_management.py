
from datetime import datetime, timedelta, timezone

import streamlit as st

from deskpilot.services.item_manager import ItemManager


def render_editor(item_type, item=None):

    data = item.model_dump() if item else {}

    fields = {}

    if item_type == "note":

        fields["content"] = st.text_area(
            "Task description",
            value=data.get("content", "")
        )

        fields["deadline"] = render_datetime(
            "Deadline",
            data.get("deadline"),
            optional=True
        )

    elif item_type == "message":

        fields["sender"] = st.text_input(
            "Sender",
            value=data.get("sender", "")
        )

        fields["subject"] = st.text_input(
            "Subject",
            value=data.get("subject", "")
        )

        fields["content"] = st.text_area(
            "Message",
            value=data.get("content", "")
        )

        fields["unread"] = st.checkbox(
            "Unread",
            value=data.get("unread", True)
        )

    elif item_type == "event":

        fields["title"] = st.text_input(
            "Event title",
            value=data.get("title", "")
        )

        fields["description"] = st.text_area(
            "Description",
            value=data.get("description", "")
        )

        fields["start_time"] = render_datetime(
            "Start time",
            data.get("start_time"),
            optional=False
        )

        fields["end_time"] = render_datetime(
            "End time",
            data.get("end_time"),
            optional=True
        )

    return fields


def render_datetime(label, value=None, optional=False):

    now = datetime.now(timezone.utc)

    default = value or (
        now + timedelta(hours=1)
    )

    default = default.astimezone(timezone.utc)

    enabled = True
    if optional:

        enabled = st.checkbox(
            f"Set {label.lower()}",
            value=value is not None
        )

    col1, col2 = st.columns(2)

    selected_date = col1.date_input(
        f"{label} date",
        value=default.date()
    )

    selected_time = col2.time_input(
        f"{label} time",
        value=default.time().replace(
            second=0,
            microsecond=0
        )
    )

    st.caption("Timezone: UTC")

    if not enabled:
        return None

    return datetime.combine(
        selected_date,
        selected_time,
        tzinfo=timezone.utc
    )


def validate_fields(item_type, fields):

    required = {
        "note": ["content"],
        "message": ["sender", "subject", "content"],
        "event": ["title"]
    }

    for name in required[item_type]:

        if not fields.get(name, "").strip():

            raise ValueError(
                f"{name} is required."
            )

    if item_type == "event":

        start = fields["start_time"]
        end = fields["end_time"]

        if end and end <= start:

            raise ValueError(
                "End time must follow start time."
            )


def item_label(item_type, item):

    if item_type == "note":
        text = item.content

    elif item_type == "message":
        text = f"{item.sender}: {item.subject}"

    else:
        text = item.title

    status = (
        "Completed"
        if item.completed
        else "Active"
    )

    return f"[{status}] {text}"


def refresh_after_change(message):

    st.session_state.agent_response = None

    st.session_state.management_message = message

    st.rerun()


def render_management(item_type):

    manager = ItemManager()

    st.header(
        f"Manage {item_type.title()}s"
    )

    message = st.session_state.pop(
        "management_message", None
    )

    if message:
        st.success(message)

    items = manager.list_items(item_type)

    active_count = sum(
        not item.completed for item in items
    )

    c1, c2 = st.columns(2)

    c1.metric("Total records", len(items))
    c2.metric("Active records", active_count)

    st.divider()

    # Create new records

    with st.expander(
        f"Add New {item_type.title()}"
    ):

        with st.form(f"create_{item_type}"):

            fields = render_editor(item_type)

            submitted = st.form_submit_button(
                "Create",
                type="primary"
            )

        if submitted:

            try:

                validate_fields(
                    item_type, fields
                )

                manager.create_item(
                    item_type, fields
                )

                refresh_after_change(
                    "Record created successfully."
                )

            except ValueError as error:

                st.error(str(error))

    st.divider()

    # Manage existing records

    st.subheader("Existing Records")

    if not items:

        st.info("No records available.")

        return

    selected_id = st.selectbox(
        "Select a record",
        options=[item.id for item in items],
        format_func=lambda item_id: item_label(
            item_type,
            next(
                item for item in items
                if item.id == item_id
            )
        ),
        key=f"select_{item_type}"
    )

    selected = manager.get_item(
        item_type, selected_id
    )

    st.caption(f"Record ID: {selected.id}")

    with st.form(
        f"edit_{item_type}_{selected.id}"
    ):

        updated_fields = render_editor(
            item_type, selected
        )

        save = st.form_submit_button(
            "Save Changes",
            type="primary"
        )

    if save:

        try:

            validate_fields(
                item_type, updated_fields
            )

            manager.update_item(
                item_type,
                selected.id,
                updated_fields
            )

            refresh_after_change(
                "Record updated successfully."
            )

        except ValueError as error:

            st.error(str(error))

    st.divider()

    action = (
        "Reopen"
        if selected.completed
        else "Mark as Completed"
    )

    if st.button(
        action,
        key=f"complete_{selected.id}"
    ):

        manager.set_completed(
            item_type,
            selected.id,
            not selected.completed
        )

        refresh_after_change(
            "Record status updated."
        )

    confirm_delete = st.checkbox(
        "Confirm permanent deletion",
        key=f"confirm_delete_{selected.id}"
    )

    if st.button(
        "Delete Record",
        disabled=not confirm_delete,
        key=f"delete_{selected.id}"
    ):

        manager.delete_item(
            item_type,
            selected.id
        )

        refresh_after_change(
            "Record deleted successfully."
        )
