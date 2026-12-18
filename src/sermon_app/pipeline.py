import asyncio
import datetime
import logging

from .config import Settings
from .date_utils import get_next_sunday
from .exceptions import (
    QuotaExceededError,
    ReadingsUnavailableError,
    SermonGenerationError,
)
from .mailer import EmailSender
from .pdf import SermonPdfBuilder
from .readings import ReadingsFetcher
from .sermon import SermonGenerator

logger = logging.getLogger(__name__)


class SermonPipeline:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._fetcher = ReadingsFetcher(settings.cookie_cache)
        self._generator = SermonGenerator(settings)
        self._pdf_builder = SermonPdfBuilder(settings)
        self._mailer = EmailSender()

    def run(self) -> None:
        target_date = get_next_sunday(self._settings.timezone)
        logger.info("Data următoarei duminici: %s", target_date)

        try:
            gospel_text = asyncio.run(self._fetcher.fetch(target_date))
        except ReadingsUnavailableError as e:
            logger.error("Nu s-au putut obține lecturile: %s", e)
            return

        try:
            sermon = self._generator.generate(gospel_text, target_date)
        except QuotaExceededError as e:
            logger.warning("Cota Gemini depășită (429). Task considerat finalizat.")
            logger.warning("Detalii: %s", e)
            return
        except SermonGenerationError as e:
            logger.error("Eroare la generarea predicii: %s", e)
            return

        pdf_path = self._pdf_builder.build(sermon, target_date)

        try:
            self._mailer.send_sermon(target_date, pdf_path)
        except Exception as e:
            logger.error("Eroare la trimiterea emailului: %s", e)
            return

        logger.info("Predica a fost trimisa cu succes!")