"""
Gerenciador de Conexão e Sessão Assíncrona PostgreSQL.

Utiliza a engine `create_async_engine` do SQLAlchemy com driver `asyncpg`
e expõe a fábrica de sessões `async_session_maker`.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine
)
from src.config.settings import settings
from src.utils.logger import logger


# Configuração do Engine Assíncrono para o PostgreSQL
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    echo=settings.DB_ECHO,  # Controlado via .env (False para não vazar queries)
    future=True
)

# Fábrica de Sessões Assíncronas
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Gerador de sessão assíncrona. Injetado em rotas, serviços ou middlewares.
    Garante que a conexão seja adequadamente fechada ao término da operação.
    """
    async with async_session_maker() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error("Erro na sessão do banco de dados. Rollback executado.", error=str(e))
            raise
        finally:
            await session.close()
