import smtplib

from email.message import EmailMessage
from app.core.config import settings

from app.utils.logger import get_logger

logger = get_logger(__name__)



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





def send_account_approved_email(
    customer_email: str,
    account_number: str
):
    try:
        message = EmailMessage()
        message["Subject"] = "Your Bank Account Has Been Approved"
        message["From"] = settings.SMTP_EMAIL
        message["To"] = customer_email

        message.set_content(
            f"""
Hello,

Congratulations!

Your bank account has been successfully approved.

Account Number: {account_number}
Status: Active

You can now use your banking account.

Thank you.
Banking Management System
"""
        )

        with smtplib.SMTP_SSL(
            settings.SMTP_HOST,
            settings.SMTP_PORT
        ) as server:
            server.login(
                settings.SMTP_EMAIL,
                settings.SMTP_PASSWORD
            )
            server.send_message(message)
            
        logger.info("Account approval email sent successfully")
    


        

    except Exception as error:
        logger.exception(f"Failed to send account approval email")