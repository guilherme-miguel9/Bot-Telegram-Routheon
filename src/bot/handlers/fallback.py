"""
Handler de Fallback (`fallback.py`).

Trata mensagens de texto que não correspondem a nenhum comando ou fluxo
conhecido, fornecendo respostas amigáveis e protegendo contra vazamentos.
"""

from aiogram import Router
from aiogram.types import Message
from src.bot.keyboards.menus import get_main_menu_keyboard

router = Router(name="fallback_router")


@router.message()
async def handle_unknown_message(message: Message):
    """
    Captura qualquer mensagem não processada pelos routers anteriores.
    """
    await message.answer(
        "🤔 **Não entendi o seu comando.**\n\n"
        "Para consultar processos no banco de dados, utilize `/buscar <termo>` ou clique nas opções abaixo:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )
