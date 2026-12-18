import datetime
import json
import logging
from pathlib import Path

from langchain.chat_models import init_chat_model
from google.genai.errors import ClientError
from google.api_core.exceptions import ResourceExhausted

from .config import Settings
from .exceptions import QuotaExceededError, SermonGenerationError

logger = logging.getLogger(__name__)


class SermonGenerator:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._model = init_chat_model(
            model=settings.model_name,
            model_provider="google-genai",
            api_key=settings.google_api_key,
            max_retries=0,
        )

    def _load_prompt_template(self) -> str:
        path = self._settings.prompt_file
        if not path.exists():
            raise FileNotFoundError(f"Fișierul prompt nu există: {path}")
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)["sermon_prompt"]

    def _build_prompt(self, gospel_text: str, sunday_date: datetime.date) -> str:
        return self._load_prompt_template().format(
            sunday_date=sunday_date.strftime("%d.%m.%Y"),
            gospel_text=gospel_text,
        )

    def generate(self, gospel_text: str, sunday_date: datetime.date) -> str:
        prompt = self._build_prompt(gospel_text, sunday_date)
        logger.info("Trimit promptul la Gemini...")
        try:
            response = self._model.invoke(prompt)
        except (ClientError, ResourceExhausted) as e:
            code = getattr(e, "code", None) or getattr(e, "status_code", None)
            if code == 429 or "RESOURCE_EXHAUSTED" in str(e):
                raise QuotaExceededError(str(e)) from e
            raise SermonGenerationError(str(e)) from e
        except Exception as e:
            raise SermonGenerationError(str(e)) from e

        text = self._extract_text(response.content)
        if not text.strip():
            raise SermonGenerationError("Gemini a returnat o predică goală.")
        return text

    @staticmethod
    def _extract_text(content) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "\n".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict) and item.get("type") == "text"
            )
        return str(content)