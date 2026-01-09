import json
import logging
from typing import Any, Dict
import httpx
from app.core.config import settings

# Configuración básica de logging para simular envíos
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("notifier")

async def send_email_notification(to_email: str, subject: str, body: str):
    """
    Simula el envío de un correo electrónico.
    En producción, aquí se usaría FastAPI-Mail o un cliente SMTP.
    """
    logger.info(f"📧 [EMAIL SIMULATED] Para: {to_email} | Asunto: {subject}")
    logger.info(f"Cuerpo: {body}")
    # TODO: Implementar smtplib para producción si se proveen credenciales
    return True

async def trigger_webhook(event_type: str, data: Dict[str, Any]):
    """
    Envía una notificación webhook a una URL configurada.
    """
    # En un sistema real, las URLs estarían en una tabla de base de datos
    webhook_url = getattr(settings, "WEBHOOK_URL", None)
    
    if not webhook_url:
        logger.info(f"🪝 [WEBHOOK SKIPPED] No hay URL configurada para evento: {event_type}")
        return False
        
    payload = {
        "event": event_type,
        "timestamp": str(logging.datetime.now()),
        "data": data
    }
    
    try:
        # En producción esto debería ser asíncrono (httpx)
        logger.info(f"🪝 [WEBHOOK SENDING] Para: {webhook_url} | Evento: {event_type}")
        # await httpx.post(webhook_url, json=payload, timeout=5)
        return True
    except Exception as e:
        logger.error(f"❌ Error enviando webhook: {str(e)}")
        return False
