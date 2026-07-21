"""
Middleware de Autenticação e Controle de Acesso (`auth_middleware.py`).

Intercepta toda mensagem recebida antes de chegar aos handlers de busca.
Se o usuário:
1. Não aceitou a LGPD -> Exibe os termos e impede consulta de processos.
2. Não possui um Código de Acesso validado -> Solicita o código e impede consulta de processos.
"""

from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession
from src.config.settings import settings
from src.services.auth_service import AuthService, AuthState
from src.utils.logger import logger
from src.utils.sanitizers import mask_telegram_id


class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Pega a sessão do banco que já foi injetada pelo DatabaseMiddleware
        session: AsyncSession = data["session"]
        auth_service = AuthService(session)

        # Determina quem é o usuário e se o evento é liberado (ex: /start, callbacks de LGPD)
        if isinstance(event, Message):
            user_id = event.from_user.id if event.from_user else None
            text = (event.text or "").strip()

            # Libera o comando /start para iniciar o fluxo de boas-vindas / digitação de código
            if text.startswith("/start") or text.startswith("/ajuda"):
                return await handler(event, data)

            if not user_id:
                return

            state = await auth_service.check_user_access_state(user_id)

            if state == AuthState.NEEDS_LGPD:
                from src.bot.keyboards.menus import get_lgpd_keyboard
                await event.answer(
                    settings.LGPD_POLICY_TEXT,
                    reply_markup=get_lgpd_keyboard(),
                    parse_mode="Markdown"
                )
                logger.info("Consulta bloqueada: aguardando consentimento LGPD", telegram_id=mask_telegram_id(user_id))
                return

            if state == AuthState.NEEDS_ACCESS_CODE:
                # Se o usuário digitou algo não sendo comando, tenta validar como se fosse código de acesso
                success, msg = await auth_service.process_code_submission(user_id, text)
                if success:
                    await event.answer(f"{msg}\n\nAgora você já pode consultar os processos utilizando `/buscar <termo>` ou `/recentes`.", parse_mode="Markdown")
                else:
                    await event.answer(f"{settings.MSG_REQUEST_ACCESS_CODE}\n\n*(Erro: {msg})*", parse_mode="Markdown")
                return

        elif isinstance(event, CallbackQuery):
            # Deixa passar callbacks do fluxo de aceite LGPD
            if event.data and event.data.startswith("lgpd_"):
                return await handler(event, data)

        # Se passou de todas as verificações ou está autorizado, prossegue para o handler
        return await handler(event, data)
