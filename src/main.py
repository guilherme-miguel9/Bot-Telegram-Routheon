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
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Conexão e verificação de tabelas no PostgreSQL concluídas com sucesso.")
    except Exception as e:
        logger.error("Falha ao conectar ou inicializar o PostgreSQL. Verifique suas credenciais no arquivo .env", error=str(e))


async def main() -> None:
    """Função principal de inicialização do Bot."""
    logger.info("=====================================================")
    logger.info("INICIANDO SERVIÇO BOT TELEGRAM ROUTHEON (LGPD SAFE)")
    logger.info("=====================================================")

    # 1. Inicializa Conexão com Banco de Dados
    await init_database()

    # 2. Inicializa o Bot Telegram
    if settings.BOT_TOKEN in ("sua_chave_do_bot_aqui", "123456789:ABCdefGHIjklMNOpqrsTUVwxyz-example"):
        logger.warning("ATENÇÃO: O BOT_TOKEN no arquivo .env ainda está configurado com o valor padrão de exemplo.")

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )

    dp = Dispatcher()

    # 3. Registro dos Middlewares
    dp.message.outer_middleware(LGPDLoggerMiddleware())
    dp.callback_query.outer_middleware(LGPDLoggerMiddleware())

    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())

    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # 4. Registro de Routers
    dp.include_router(start.router)
    dp.include_router(process_query.router)
    dp.include_router(fallback.router)

    # 5. Inicializa o Polling
    try:
        logger.info("Serviço em execução. Ouvindo eventos do Telegram...")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error("Erro fatal na execução do Dispatcher do Bot.", error=str(e))
    finally:
        logger.info("Encerrando conexões com PostgreSQL e Bot...")
        await engine.dispose()
        await bot.session.close()
        logger.info("Serviço encerrado com sucesso.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Execução interrompida pelo usuário.")
