import asyncio
import datetime
import os
import json
from zoneinfo import ZoneInfo
from fpdf import FPDF
from dotenv import load_dotenv
from send_email import send_email
from langchain.chat_models import init_chat_model

from google.genai.errors import ClientError
from google.api_core.exceptions import ResourceExhausted

from catholic_mass_readings import USCCB
from catholic_mass_readings.challenge import BrowserConfig, ChallengeError


# Load environment variables
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


class QuotaExceededError(Exception):
    """Cota Gemini API a fost depășită (429)."""
    pass


# --------------------------------------------------
# CALCULATE NEXT SUNDAY
# --------------------------------------------------

def get_next_sunday() -> datetime.date:
    """Return the next Sunday in the Europe/Bucharest timezone."""

    today = datetime.datetime.now(
        ZoneInfo("Europe/Bucharest")
    ).date()

    days_until_sunday = (6 - today.weekday()) % 7

    # If today is Sunday, select the following Sunday
    if days_until_sunday == 0:
        days_until_sunday = 7

    return today + datetime.timedelta(days=days_until_sunday)


# --------------------------------------------------
# RETRIEVE SUNDAY READINGS
# --------------------------------------------------

async def get_sunday_gospel(date: datetime.date):
    """Retrieve USCCB readings and convert them to text."""

    config = BrowserConfig(
        headless=False,
        timeout=90,
        cookie_cache=os.path.expanduser(
            "~/.cache/catholic-mass-readings/cookies.json"
        )
    )

    print(f"\nSearching readings for: {date}")

    try:
        async with USCCB(config) as usccb:

            print("USCCB browser initialized.")

            mass = await usccb.get_mass_from_date(date)

            if mass is None:
                print("ERROR: Mass is None!")
                return None

            print("Mass successfully retrieved:")

            result = str(mass)

            print("Readings successfully extracted.")
            print("Result length:", len(result))

            return result

    except ChallengeError as e:
        print("JAVASCRIPT CHALLENGE ERROR:", repr(e))
        return None

    except Exception as e:
        print("UNEXPECTED ERROR:", repr(e))

        import traceback
        traceback.print_exc()

        return None


# --------------------------------------------------
# GENERATE SERMON
# --------------------------------------------------

def generate_sermon(
    gospel_text: str,
    sunday_date: datetime.date
) -> str:
    """Generate a Catholic Sunday sermon using Gemini."""

    if not GOOGLE_API_KEY:
        raise ValueError(
            "GOOGLE_API_KEY nu este definit în fișierul .env"
        )

    # Load JSON prompt
    prompt_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "promt.json"
    )

    if not os.path.exists(prompt_path):
        raise FileNotFoundError(
            f"Fișierul prompt.json nu există: {prompt_path}"
        )

    with open(prompt_path, "r", encoding="utf-8") as file:
        prompt_config = json.load(file)

    prompt_template = prompt_config["sermon_prompt"]

    # Insert readings and Sunday date
    prompt = prompt_template.format(
        sunday_date=sunday_date.strftime("%d.%m.%Y"),
        gospel_text=gospel_text
    )

    # Initialize Gemini (no automatic retries)
    model = init_chat_model(
        model="gemini-3-flash-preview",
        model_provider="google-genai",
        api_key=GOOGLE_API_KEY,
        max_retries=0
    )

    print("Sending prompt to Gemini...")

    try:
        response = model.invoke(prompt)
    except (ClientError, ResourceExhausted) as e:
        code = getattr(e, "code", None) or getattr(e, "status_code", None)
        if code == 429 or "RESOURCE_EXHAUSTED" in str(e):
            raise QuotaExceededError(str(e)) from e
        raise

    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))

        return "\n".join(text_parts)

    return str(content)


# --------------------------------------------------
# CREATE PDF
# --------------------------------------------------

def create_sermon_pdf(sermon: str, sunday_date: datetime.date) -> str:
    """Create a PDF containing the Sunday sermon."""

    base_dir = os.path.dirname(os.path.abspath(__file__))
    font_dir = os.path.join(base_dir, "..", "fonts")

    # Output path
    output_dir = os.path.join(base_dir, "predici")
    os.makedirs(output_dir, exist_ok=True)
    filename = f"predica_{sunday_date.strftime('%d_%m_%Y')}.pdf"
    pdf_path = os.path.join(output_dir, filename)

    # Create PDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # Register Unicode fonts (must exist in fonts/)
    pdf.add_font("DejaVu", "", os.path.join(font_dir, "DejaVuSans.ttf"))
    pdf.add_font("DejaVu", "B", os.path.join(font_dir, "DejaVuSans-Bold.ttf"))

    pdf.add_page()

    pdf.set_font("DejaVu", "B", 18)
    pdf.multi_cell(0, 12, "Predica duminicală", align="C")

    pdf.ln(3)

    pdf.set_font("DejaVu", "", 11)
    pdf.cell(
        0, 8,
        sunday_date.strftime("Duminica, %d.%m.%Y"),
        ln=1,
        align="C"
    )

    pdf.ln(10)

    pdf.set_font("DejaVu", "", 12)
    pdf.multi_cell(0, 7, sermon)

    pdf.output(pdf_path)

    print(f"PDF creat: {pdf_path}")

    return pdf_path


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    # Automatically calculate next Sunday
    target_date = get_next_sunday()

    print("\n===================================")
    print("SUNDAY SERMON GENERATOR")
    print("===================================")
    print(f"Data următoarei duminici: {target_date}")
    print("===================================\n")

    # Retrieve readings
    print("Se descarcă lecturile...")

    gospel_text = asyncio.run(
        get_sunday_gospel(target_date)
    )

    if not gospel_text:
        print(
            f"Nu s-au putut obține lecturile pentru {target_date}"
        )
        return

    print("\nTextul lecturilor:")
    print(gospel_text)

    # Generate sermon
    print("\nSe generează predica...")

    try:
        sermon = generate_sermon(
            gospel_text=gospel_text,
            sunday_date=target_date
        )

        if not sermon.strip():
            print("Gemini a returnat o predică goală.")
            return

    except QuotaExceededError as e:
        print("Cota Gemini API depășită (429). Task considerat finalizat.")
        print(f"Detalii: {e}")
        return  # exit code 0 — task reușit

    except Exception as e:
        print(f"Eroare la generarea predicii: {e}")
        return

    print("\n===================================")
    print("PREDICA GENERATĂ")
    print("===================================\n")

    pdf_path = create_sermon_pdf(
        sermon=sermon,
        sunday_date=target_date
    )

    print(sermon)

    # Prepare email
    body = (
        "Buna ziua!\n\n"
        "Atasat gasiti predica duminicala pentru "
        + target_date.strftime("%d.%m.%Y")
        + ".\n\n"
        "Cu bine!"
    )

    try:
        send_email(
            message=body,
            attachment_path=pdf_path
        )

        print("\nPredica a fost trimisa cu succes!")

    except Exception as e:
        print(f"Eroare la trimiterea emailului: {e}")


# --------------------------------------------------
# ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    main()