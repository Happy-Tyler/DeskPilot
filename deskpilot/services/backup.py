
import sqlite3

from datetime import datetime, timezone

from deskpilot.config import DATA_DIR, DATABASE_PATH


BACKUP_DIR = DATA_DIR / "backups"


def create_backup(
    source=DATABASE_PATH,
    destination_dir=BACKUP_DIR
):

    if not source.exists():

        raise FileNotFoundError(
            "Database does not exist."
        )

    destination_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    destination = (
        destination_dir
        / f"deskpilot_{timestamp}.db"
    )

    source_connection = sqlite3.connect(source)

    try:

        destination_connection = sqlite3.connect(
            destination
        )

        try:

            source_connection.backup(
                destination_connection
            )

        finally:

            destination_connection.close()

    except Exception:

        destination.unlink(missing_ok=True)

        raise

    finally:

        source_connection.close()

    return destination


if __name__ == "__main__":

    backup = create_backup()

    print("Backup created:", backup)
