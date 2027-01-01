"""Project settings in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "drishti.db"
MODEL = "gemini-3.8-flash"
RUBRIC_VERSION = "v1"
PROMPT_VERSION = "v1"


def get_api_key():
    load_dotenv(ROOT / ".env")
    return os.getenv("GEMINI_API_KEY")
