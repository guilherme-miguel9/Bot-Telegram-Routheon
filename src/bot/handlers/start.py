"""
Handlers de Início e Autenticação (`start.py`).

Gerencia o comando `/start`, apresenta a política LGPD e orienta a digitação
do Código de Acesso para liberação do usuário no banco de dados.
"""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from src.config.settings import settings
from src.services.auth_service import AuthService, AuthState
from src.bot.keyboards.menus import get_lgpd_keyboard, get_main_menu_keyboard

router = Router(name="start_router")


@router.message(Command("start"))
async def cmd_start(message: Message, session: AsyncSession):
    """
    Comando `/start`. Verifica o status do usuário no PostgreSQL e orienta:
    - Se precisa aceitar LGPD -> exibe política.
    - Se precisa de Código de Acesso -> pede o código.
    - Se já está autorizado -> exibe menu de consulta.
    """
    if not message.from_user:
        return

    auth_service = AuthService(session)
    state = await auth_service.check_user_access_state(message.from_user.id)

    if state == AuthState.NEEDS_LGPD:
        await message.answer(
            settings.LGPD_POLICY_TEXT,
            reply_markup=get_lgpd_keyboard(),
            parse_mode="Markdown"
        )
        return

    if state == AuthState.NEEDS_ACCESS_CODE:
        await message.answer(
            settings.MSG_REQUEST_ACCESS_CODE,
            parse_mode="Markdown"
        )
        return

    await message.answer(
        f"🤖 **Bem-vindo de volta ao Bot Routheon!**\n\n"
        "Seu acesso está ativo e seguro. Escolha uma das opções abaixo ou digite `/buscar <termo>` para consultar informações dos processos:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.callback_query(F.data.in_({"lgpd_accept", "lgpd_decline"}))
async def callback_lgpd_action(callback: CallbackQuery, session: AsyncSession):
    """Trata os cliques nos botões 'Aceito' ou 'Recuso' dos termos LGPD."""
    if not callback.from_user or not callback.message:
        return

    auth_service = AuthService(session)
    consented = (callback.data == "lgpd_accept")

    await auth_service.process_lgpd_decision(callback.from_user.id, consented)

    if consented:
        # Após aceitar a LGPD, checa se ainda precisa de código de acesso
        state = await auth_service.check_user_access_state(callback.from_user.id)
        if state == AuthState.NEEDS_ACCESS_CODE:
            await callback.message.edit_text(
                f"✅ **Termos LGPD aceitos com sucesso!**\n\n{settings.MSG_REQUEST_ACCESS_CODE}",
                parse_mode="Markdown"
            )
        else:
            await callback.message.edit_text(
                "✅ **Termos aceitos e acesso liberado!**\n\n"
                "Você já pode consultar informações de processos digitando `/buscar <termo>` ou `/recentes`.",
                reply_markup=get_main_menu_keyboard(),
                parse_mode="Markdown"
            )
    else:
        await callback.message.edit_text(
            "❌ **Acesso Recusado.** Como você não concordou com os termos de privacidade LGPD, não poderemos realizar consultas no banco de dados.\n\n"
            "Se mudar de ideia, digite `/start` a qualquer momento.",
            parse_mode="Markdown"
        )
    await callback.answer()
