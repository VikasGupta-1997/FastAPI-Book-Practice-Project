from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from src.config.settings import Config
import logging

logger = logging.getLogger(__name__)

def get_email_conf(sender_email: str = None, sender_name: str = None) -> ConnectionConfig:
    return ConnectionConfig(
        MAIL_USERNAME=Config.MAIL_USERNAME,
        MAIL_PASSWORD=Config.MAIL_PASSWORD,
        MAIL_FROM=sender_email or Config.MAIL_FROM,
        MAIL_FROM_NAME=sender_name or getattr(Config, "MAIL_FROM_NAME", None),
        MAIL_PORT=Config.MAIL_PORT,
        MAIL_SERVER=Config.MAIL_SERVER,
        MAIL_STARTTLS=True,    # ✅ v3 uses MAIL_STARTTLS instead of MAIL_TLS
        MAIL_SSL_TLS=False, 
        USE_CREDENTIALS=True
    )

class EmailService:
    async def send_email(self, recipients: list[str], subject: str, body: str, subtype: str = "plain", sender: str = None):
        conf = get_email_conf(sender_email=sender)
        message = MessageSchema(
            subject=subject,
            recipients=recipients,
            body=body,
            subtype=subtype
        )
        fm = FastMail(conf)
        try:
            await fm.send_message(message)
        except Exception as e:
            logger.error(f"Failed to send email to {recipients}: {str(e)}")
