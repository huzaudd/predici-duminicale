
import os
import smtplib
import ssl

from email.message import EmailMessage


def send_email(message: str, attachment_path: str = None):
    host = "smtp.gmail.com"
    port = 465

    username = os.getenv("EMAIL_USERNAME")
    password = os.getenv("EMAIL_APP_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")

    if not username or not password or not receiver:
        raise ValueError(
            "Lipsesc EMAIL_USERNAME, EMAIL_APP_PASSWORD "
            "sau EMAIL_RECEIVER din fișierul .env"
        )

    email = EmailMessage()

    email["From"] = username
    email["To"] = receiver
    email["Subject"] = "Predică duminicală"

    email.set_content(message)

    # Atașăm PDF-ul
    if attachment_path:
        if not os.path.isfile(attachment_path):
            raise FileNotFoundError(
                f"PDF-ul nu există: {attachment_path}"
            )

        with open(attachment_path, "rb") as file:
            pdf_data = file.read()

        filename = os.path.basename(attachment_path)

        email.add_attachment(
            pdf_data,
            maintype="application",
            subtype="pdf",
            filename=filename
        )

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(
        host,
        port,
        context=context
    ) as server:
        server.login(username, password)
        server.send_message(email)

    print("Email trimis cu succes!")
