
import logging

from logging.handlers import RotatingFileHandler

from deskpilot.config import DATA_DIR


LOG_DIR = DATA_DIR / "logs"


def configure_logging():

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    logger = logging.getLogger()

    logger.setLevel(logging.INFO)

    log_path = LOG_DIR / "deskpilot.log"

    for existing in logger.handlers:

        if isinstance(existing, RotatingFileHandler):

            if existing.baseFilename == str(
                log_path.resolve()
            ):
                return

    handler = RotatingFileHandler(
        log_path,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)
