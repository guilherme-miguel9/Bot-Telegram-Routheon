"""
Teclados Interativos (Inline Keyboards).

Constrói os botões de aceite da política LGPD e botões de navegação rápida
com formatação limpa e formal.
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from src.config.settings import settings


def get_lgpd_keyboard() -> InlineKeyboardMarkup:
    """Retorna teclado inline com botões para Aceitar ou Recusar os termos LGPD."""
    buttons = [
        [
            InlineKeyboardButton(
                text=settings.LGPD_CONSENT_BUTTON_TEXT,
                callback_data="lgpd_accept"
            )
        ],
        [
            InlineKeyboardButton(
                text=settings.LGPD_DECLINE_BUTTON_TEXT,
                callback_data="lgpd_decline"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Retorna teclado com atalhos de consulta rápida de processos sem símbolos."""
    buttons = [
        [
            InlineKeyboardButton(text="Listar Processos Recentes", callback_data="query_recent")
        ],
        [
            InlineKeyboardButton(text="Ajuda / Como Buscar", callback_data="query_help")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
