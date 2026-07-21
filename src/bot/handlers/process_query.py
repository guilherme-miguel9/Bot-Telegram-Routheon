"""
Handlers para Consulta de Informações de Processos (`process_query.py`).

Responde aos comandos `/buscar <termo>`, `/recentes`, `/ajuda` e interações via botões
para retirar e exibir os dados de processos do PostgreSQL de forma segura e formal.
"""

from aiogram import Router, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from src.services.process_service import ProcessService
from src.repositories.process_repository import ProcessRepository
from src.bot.keyboards.menus import get_main_menu_keyboard

router = Router(name="process_query_router")


@router.message(Command("buscar"))
async def cmd_search_process(message: Message, command: CommandObject, session: AsyncSession):
    """
    Comando `/buscar <termo>`.
    Pesquisa processos no banco por código, título, etapa ou palavra-chave.
    """
    if not command.args or not command.args.strip():
        await message.answer(
            "Como utilizar a busca:\n"
            "Digite `/buscar <termo>`\n\n"
            "Exemplo: `/buscar PROC-101` ou `/buscar inspecao`",
            parse_mode="Markdown"
        )
        return

    process_service = ProcessService(session)
    count, response_text = await process_service.search_and_format(command.args.strip())

    await message.answer(
        response_text,
        reply_markup=get_main_menu_keyboard() if count > 0 else None,
        parse_mode="Markdown"
    )


@router.message(Command("recentes"))
async def cmd_list_recent(message: Message, session: AsyncSession):
    """Comando `/recentes`. Lista os últimos processos ativos no sistema."""
    repo = ProcessRepository(session)
    results = await repo.list_recent_or_active(limit=5)

    if not results:
        await message.answer("Nenhum processo ativo encontrado no banco de dados no momento.")
        return

    process_service = ProcessService(session)
    cards = [process_service.format_process_card(p) for p in results]
    response_text = "Últimos Processos Ativos:\n\n" + "\n".join(cards)

    await message.answer(response_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")


@router.callback_query(F.data == "query_recent")
async def callback_query_recent(callback: CallbackQuery, session: AsyncSession):
    """Ação do botão 'Listar Processos Recentes' no menu."""
    if not callback.message:
        return
    repo = ProcessRepository(session)
    results = await repo.list_recent_or_active(limit=5)

    if not results:
        await callback.message.answer("Nenhum processo ativo encontrado no banco de dados no momento.")
    else:
        process_service = ProcessService(session)
        cards = [process_service.format_process_card(p) for p in results]
        response_text = "Últimos Processos Ativos:\n\n" + "\n".join(cards)
        await callback.message.answer(response_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")
    await callback.answer()


@router.callback_query(F.data == "query_help")
async def callback_query_help(callback: CallbackQuery):
    """Ação do botão de Ajuda."""
    if not callback.message:
        return
    help_text = (
        "Guia de Consulta ao Banco de Processos:\n\n"
        "1. `/buscar <termo>` — Pesquisa por código identificador (exemplo: `PROC-101`), título ou palavra-chave contida no processo.\n"
        "2. `/recentes` — Lista rapidamente os últimos processos atualizados disponíveis no sistema.\n"
        "3. `/start` — Retorna ao menu inicial e verifica suas permissões de acesso.\n\n"
        "Segurança: Todas as requisições são monitoradas em conformidade com as normas da LGPD."
    )
    await callback.message.answer(help_text, reply_markup=get_main_menu_keyboard(), parse_mode="Markdown")
    await callback.answer()
