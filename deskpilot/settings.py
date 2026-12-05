
import json

from pydantic import BaseModel, Field

from deskpilot.config import DATA_DIR


SETTINGS_PATH = DATA_DIR / "settings.json"


class Settings(BaseModel):

    model_name: str = "qwen3:1.7b"

    monitoring_enabled: bool = True

    monitoring_interval_seconds: int = Field(
        default=30,
        ge=10,
        le=3600
    )

    notifications_enabled: bool = True

    snooze_minutes: int = Field(
        default=15,
        ge=1,
        le=1440
    )

    backup_enabled: bool = True


def load_settings(path=SETTINGS_PATH):

    if not path.exists():
        return Settings()

    return Settings.model_validate_json(
        path.read_text(encoding="utf-8")
    )


def save_settings(settings, path=SETTINGS_PATH):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        settings.model_dump_json(indent=4),
        encoding="utf-8"
    )

    temporary.replace(path)


if __name__ == "__main__":

    settings = load_settings()

    save_settings(settings)

    print(settings.model_dump_json(indent=4))
