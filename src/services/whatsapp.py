"""
WhatsApp Client - versão simplificada
"""
import logging

logger = logging.getLogger(__name__)

class WhatsAppClient:
    """
    Cliente para WhatsApp Business API
    (implementação completa depois)
    """
    
    def __init__(self, api_key: str = "mock_key"):
        self.api_key = api_key
        logger.info("✅ WhatsAppClient inicializado (modo mock)")
    
    def send_message(self, to: str, message: str) -> dict:
        """
        Envia mensagem (mock por enquanto)
        """
        logger.info(f"[MOCK] Enviaria mensagem para {to}: {message[:50]}...")
        return {"status": "mock_sent", "to": to}