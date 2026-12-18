import logging
from pathlib import Path

from send_email import send_email as _send_email

logger = logging.getLogger(__name__)


class EmailSender:
    def send_sermon(self, sunday_date, pdf_path: Path) -> None:
        body = (
            "Buna ziua!\n\n"
            f"Atasat gasiti predica duminicala pentru {sunday_date:%d.%m.%Y}.\n\n"
            "Cu bine!"
        )
        _send_email(message=body, attachment_path=str(pdf_path))
        logger.info("Email trimis cu succes.")