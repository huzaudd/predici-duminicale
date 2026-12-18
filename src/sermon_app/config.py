import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    google_api_key: str
    model_name: str = "gemini-3-flash-preview"
    timezone: str = "Europe/Bucharest"
    prompt_file: Path = BASE_DIR / "promt.json"
    font_dir: Path = BASE_DIR / ".." / "fonts"
    output_dir: Path = BASE_DIR / "predici"
    cookie_cache: Path = Path(
        os.path.expanduser("~/.cache/catholic-mass-readings/cookies.json")
    )

    @classmethod
    def load(cls) -> "Settings":
        key = os.getenv("GOOGLE_API_KEY")
        if not key:
            raise ValueError("GOOGLE_API_KEY nu este definit în .env")
        return cls(google_api_key=key)