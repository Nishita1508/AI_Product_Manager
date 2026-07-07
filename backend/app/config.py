import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = Path(os.environ.get("DATABASE_URL", str(BASE_DIR / "data" / "tasks.db")))
if DATABASE_PATH.as_posix().startswith("file:"):
    DATABASE_PATH = Path(DATABASE_PATH.as_posix().replace("file:", "", 1))
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
PORT = int(os.environ.get("PORT", "8000"))
