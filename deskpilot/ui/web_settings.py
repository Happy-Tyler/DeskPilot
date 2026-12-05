
import os
from urllib.request import urlopen
import json

import streamlit as st

from deskpilot.settings import (
    load_settings,
    save_settings
)

from deskpilot.services.backup import create_backup


def get_ollama_status():

    try:

        with urlopen(
            "http://127.0.0.1:11434/api/tags",
            timeout=3
        ) as response:

            data = json.load(response)

        models = [
            model["name"]
            for model in data.get("models", [])
        ]

        return True, models

    except Exception:

        return False, []


def get_memory_status():

    try:

        with open("/proc/meminfo") as file:

            values = {}

            for line in file:

                key, value = line.split(":", 1)

                values[key] = int(
                    value.strip().split()[0]
                )

        total = values["MemTotal"] / 1024**2

        available = (
            values["MemAvailable"] / 1024**2
        )

        return total, available

    except Exception:

        return None, None


def render_settings():

    st.header("Settings")

    settings = load_settings()

    message = st.session_state.pop(
        "settings_message", None
    )

    if message:
        st.success(message)

    # System information

    st.subheader("System Status")

    online, installed_models = get_ollama_status()

    total, available = get_memory_status()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "CPU cores",
        os.cpu_count() or "Unknown"
    )

    col2.metric(
        "Total RAM",
        f"{total:.2f} GiB"
        if total is not None else "Unknown"
    )

    col3.metric(
        "Available RAM",
        f"{available:.2f} GiB"
        if available is not None else "Unknown"
    )

    if online:

        st.success("Ollama is running.")

    else:

        st.warning(
            "Ollama is unavailable. "
            "DeskPilot can use fallback responses."
        )

    if installed_models:

        st.write("Installed models:")

        for model in installed_models:

            st.text(model)

    st.divider()

    # Configuration

    st.subheader("Application Configuration")

    model_options = sorted(set(
        installed_models
        + [
            "qwen3:0.6b",
            "qwen3:1.7b",
            settings.model_name
        ]
    ))

    with st.form("application_settings"):

        model_name = st.selectbox(
            "Language model",
            options=model_options,
            index=model_options.index(
                settings.model_name
            )
        )

        monitoring_enabled = st.checkbox(
            "Enable automatic monitoring",
            value=settings.monitoring_enabled
        )

        interval = st.number_input(
            "Monitoring interval (seconds)",
            min_value=10,
            max_value=3600,
            value=settings.monitoring_interval_seconds,
            step=10
        )

        notifications_enabled = st.checkbox(
            "Enable notifications",
            value=settings.notifications_enabled
        )

        snooze_minutes = st.number_input(
            "Default snooze duration (minutes)",
            min_value=1,
            max_value=1440,
            value=settings.snooze_minutes
        )

        submitted = st.form_submit_button(
            "Save Settings",
            type="primary"
        )

    if submitted:

        if online and model_name not in installed_models:

            st.error(
                "The selected model is not installed "
                "in Ollama."
            )

        else:

            try:

                settings.model_name = model_name

                settings.monitoring_enabled = (
                    monitoring_enabled
                )

                settings.monitoring_interval_seconds = (
                    int(interval)
                )

                settings.notifications_enabled = (
                    notifications_enabled
                )

                settings.snooze_minutes = int(
                    snooze_minutes
                )

                save_settings(settings)

                st.session_state.pop(
                    "web_monitoring_enabled", None
                )

                st.session_state.pop(
                    "web_snooze_duration", None
                )

                st.session_state.agent_response = None

                st.session_state.settings_message = (
                    "Settings saved successfully."
                )

                st.rerun()

            except Exception as error:

                st.error(str(error))

    st.divider()

    # Backup

    st.subheader("Database Backup")

    st.write(
        "Create a backup of your notes, messages, "
        "events and notification records."
    )

    if st.button("Create Database Backup"):

        try:

            backup = create_backup()

            st.session_state.backup_path = str(backup)

            st.session_state.backup_data = (
                backup.read_bytes()
            )

            st.session_state.backup_name = backup.name

        except Exception as error:

            st.error(f"Backup failed: {error}")

    if "backup_data" in st.session_state:

        st.success("Database backup available.")

        st.download_button(
            "Download Database Backup",
            data=st.session_state.backup_data,
            file_name=st.session_state.backup_name,
            mime="application/octet-stream"
        )

    st.divider()

    st.caption(
        "DeskPilot v0.1.0 | Streamlit | "
        "LangGraph | SQLite | Ollama"
    )
