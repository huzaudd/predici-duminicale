import datetime
import logging
from pathlib import Path

from fpdf import FPDF

from .config import Settings

logger = logging.getLogger(__name__)


class SermonPdfBuilder:
    def __init__(self, settings: Settings):
        self._settings = settings

    def build(self, sermon: str, sunday_date: datetime.date) -> Path:
        output_dir = self._settings.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = output_dir / f"predica_{sunday_date.strftime('%d_%m_%Y')}.pdf"

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=20)

        font_dir = self._settings.font_dir
        pdf.add_font("DejaVu", "", str(font_dir / "DejaVuSans.ttf"))
        pdf.add_font("DejaVu", "B", str(font_dir / "DejaVuSans-Bold.ttf"))

        pdf.add_page()
        pdf.set_font("DejaVu", "B", 18)
        pdf.multi_cell(0, 12, "Predica duminicală", align="C")
        pdf.ln(3)
        pdf.set_font("DejaVu", "", 11)
        pdf.cell(0, 8, sunday_date.strftime("Duminica, %d.%m.%Y"), ln=1, align="C")
        pdf.ln(10)
        pdf.set_font("DejaVu", "", 12)
        pdf.multi_cell(0, 7, sermon)

        pdf.output(str(pdf_path))
        logger.info("PDF creat: %s", pdf_path)
        return pdf_path