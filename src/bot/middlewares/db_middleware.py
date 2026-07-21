"""
Middleware do Banco de Dados (`db_middleware.py`).

Abre uma sessão assíncrona do PostgreSQL (`AsyncSession`) para cada evento
(mensagem ou callback) e injeta no dicionário `data["session"]`, garantindo
fechamento automático ao final do processamento.
"""

from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from src.database.session import async_session_maker
from src.utils.logger import logger


class DatabaseMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        async with async_session_maker() as session:
            data["session"] = session
            try:
                result = await handler(event, data)
                return result
            except Exception as e:
                await session.rollback()
                logger.error("Erro em handler do Telegram. Rollback executado no DB.", error=str(e))
                raise
