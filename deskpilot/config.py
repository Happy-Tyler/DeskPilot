
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DATABASE_PATH = DATA_DIR / "deskpilot.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
