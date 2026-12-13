import smtplib

from email.message import EmailMessage

from app.core.config import settings


def send_otp_email(receiver_email: str, otp: str):

    message = EmailMessage()

    message["Subject"] = "Banking System - Password Reset OTP"
    message["From"] = settings.SMTP_EMAIL
    message["To"] = receiver_email

    message.set_content(
        f"""
Hello,

Your Banking System password reset OTP is:

{otp}

This OTP is valid for 5 minutes.

If you did not request this password reset, ignore this email.

Regards,
Banking System Team
"""
    )

    with smtplib.SMTP_SSL(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=20
    ) as server:

        server.login(
            settings.SMTP_EMAIL,
            settings.SMTP_PASSWORD
        )

        server.send_message(message)