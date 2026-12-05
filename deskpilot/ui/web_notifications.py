
from datetime import datetime, timezone

import streamlit as st

from deskpilot.services.notifications import (
    NotificationService
)

from deskpilot.settings import load_settings


def render_notifications():

    settings = load_settings()

    st.subheader("Automatic Monitoring")

    enabled = st.checkbox(
        "Enable automatic monitoring",
        value=settings.monitoring_enabled,
        key="web_monitoring_enabled"
    )

    interval = settings.monitoring_interval_seconds

    @st.fragment(
        run_every=interval if enabled else None
    )
    def notification_panel():

        if not enabled:

            st.info("Automatic monitoring paused.")

            return

        if not settings.notifications_enabled:

            st.info("Notifications are disabled.")

            return

        try:

            service = NotificationService()

            alerts = service.scan()

        except Exception as error:

            st.error(f"Monitoring error: {error}")

            return

        st.success("Automatic monitoring active")

        c1, c2 = st.columns(2)

        c1.metric(
            "Active notifications",
            len(alerts)
        )

        c2.metric(
            "Check interval",
            f"{interval}s"
        )

        now = datetime.now(timezone.utc)

        st.caption(
            f"Last checked: {now:%H:%M:%S} UTC"
        )

        snooze_minutes = st.selectbox(
            "Snooze duration",
            options=sorted(set([
                5, 15, 30, 60,
                settings.snooze_minutes
            ])),
            index=sorted(set([
                5, 15, 30, 60,
                settings.snooze_minutes
            ])).index(settings.snooze_minutes),
            format_func=lambda x: f"{x} minutes",
            key="web_snooze_duration"
        )

        if not alerts:

            st.info("No active notifications.")

        for alert in alerts:

            with st.container(border=True):

                if alert["level"] in (
                    "overdue",
                    "deadline_15",
                    "event_5"
                ):

                    st.error(alert["title"])

                else:

                    st.warning(alert["title"])

                st.text(alert["message"])

                col1, col2 = st.columns(2)

                if col1.button(
                    f"Snooze {snooze_minutes}m",
                    key=f"snooze_{alert['key']}"
                ):

                    service.snooze_alert(
                        alert,
                        snooze_minutes
                    )

                    st.rerun()

                if col2.button(
                    "Dismiss",
                    key=f"dismiss_{alert['key']}"
                ):

                    service.mark_delivered(
                        alert["key"]
                    )

                    st.rerun()

    notification_panel()
