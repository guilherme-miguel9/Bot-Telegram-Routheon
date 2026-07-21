"""
Middleware de Logging Seguro LGPD (`lgpd_logger_middleware.py`).

Registra a chegada de mensagens ou cliques em botões sem expor informações
sensíveis no log do servidor (mascara IDs de usuário, textos que possam
conter códigos ou telefones).
"""

from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from src.utils.logger import logger
from src.utils.sanitizers import mask_telegram_id, mask_access_code


class LGPDLoggerMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        if isinstance(event, Message):
            user_id = event.from_user.id if event.from_user else None
            msg_text = event.text or "[sem texto]"
            
            # Se for comando ou provável código de acesso, mascara o conteúdo
            if msg_text.startswith("/") or len(msg_text) <= 20:
                logged_text = msg_text if msg_text.startswith("/") else mask_access_code(msg_text)
            else:
                logged_text = "[MENSAGEM_TEXTO_REDACTED]"

            logger.info(
                "Mensagem Telegram Recebida",
                telegram_id=mask_telegram_id(user_id),
                content=logged_text
            )
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id if event.from_user else None
            logger.info(
                "Callback Query Telegram Recebido",
                telegram_id=mask_telegram_id(user_id),
                action=event.data
            )

        return await handler(event, data)
