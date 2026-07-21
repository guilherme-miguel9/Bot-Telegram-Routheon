"""
Ponto de Entrada Principal (`src/main.py`).

Inicializa o Bot Telegram (`aiogram 3`), gerencia a engine assíncrona do
PostgreSQL (`SQLAlchemy 2.0`), registra os middlewares de sanitização LGPD,
conexão DB e controle de acesso e inicia o Dispatcher.
"""

import asyncio
import sys
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from src.config.settings import settings
from src.database.session import engine
from src.database.base import Base
import src.models  # Força registro do metadata do ORM
from src.utils.logger import logger

# Importa middlewares
from src.bot.middlewares.db_middleware import DatabaseMiddleware
from src.bot.middlewares.lgpd_logger_middleware import LGPDLoggerMiddleware
from src.bot.middlewares.auth_middleware import AuthMiddleware

# Importa handlers
from src.bot.handlers import start, process_query, fallback


async def init_database() -> None:
    """
    Verifica a conexão com o banco e opcionalmente cria as tabelas caso não existam
    (recomendado usar Alembic em produção para versionamento).
    """
    try:
        async with engine.begin() as conn:
            # Em modo dev ou primeira instância, podemos rodar run_sync(Base.metadata.create_all)
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Conexão e verificação de tabelas no PostgreSQL concluídas com sucesso.")
    except Exception as e:
        logger.error("Falha ao conectar ou inicializar o PostgreSQL. Verifique suas credenciais no .env", error=str(e))
        # Não damos raise fatal aqui para permitir depuração caso o banco esteja desligado localmente
        # Em produção, pode-se optar por sys.exit(1) se o banco for estritamente obrigatório na partida


async def main() -> None:
    """Função principal de inicialização do Bot."""
    logger.info("=====================================================")
    logger.info("🤖 INICIANDO BOT TELEGRAM ROUTHEON (LGPD SAFE) 🤖")
    logger.info("=====================================================")

    # 1. Inicializa Conexão com Banco de Dados
    await init_database()

    # 2. Inicializa o Bot Telegram
    if settings.BOT_TOKEN == "123456789:ABCdefGHIjklMNOpqrsTUVwxyz-example":
        logger.warning("ATENÇÃO: O BOT_TOKEN no .env ainda está com o valor padrão de exemplo.")

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )

    dp = Dispatcher()

    # 3. Registro dos Middlewares (A ordem de registro impacta a execução: externa -> interna)
    # Primeiro: log seguro que intercepta a requisição antes de tudo
    dp.message.outer_middleware(LGPDLoggerMiddleware())
    dp.callback_query.outer_middleware(LGPDLoggerMiddleware())

    # Segundo: injeção de sessão do banco de dados para os handlers
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())

    # Terceiro: verificação de segurança, autorização por código de acesso e LGPD
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # 4. Registro de Routers dos Handlers (ordem importa: comandos específicos -> fallback)
    dp.include_router(start.router)
    dp.include_router(process_query.router)
    dp.include_router(fallback.router)

    # 5. Inicializa o Polling
    try:
        logger.info("Bot está rodando e ouvindo mensagens do Telegram...")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error("Erro fatal na execução do Dispatcher do Bot.", error=str(e))
    finally:
        logger.info("Encerrando conexões com PostgreSQL e Bot...")
        await engine.dispose()
        await bot.session.close()
        logger.info("Bot encerrado com sucesso.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Execução interrompida pelo usuário.")
