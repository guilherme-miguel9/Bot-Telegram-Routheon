"""
Repositório para Consulta de Processos (`process_repository.py`).

Isola as buscas de informações de processo no banco de dados com queries
parametrizadas seguras, suportando filtros por código, título ou palavra-chave.
"""

from typing import Sequence, Optional
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.process_info import ProcessInfo
from src.utils.logger import logger


class ProcessRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_code(self, process_code: str) -> Optional[ProcessInfo]:
        """Busca informação do processo pelo código identificador exato (ex: PROC-101)."""
        stmt = select(ProcessInfo).where(
            ProcessInfo.process_code.ilike(process_code.strip()),
            ProcessInfo.is_active == True
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def search_processes(self, query_text: str, limit: int = 10) -> Sequence[ProcessInfo]:
        """
        Realiza busca parametrizada por termo no código, título, etapa ou palavras-chave.
        Protegido nativamente pelo ORM contra injeção de SQL.
        """
        term = f"%{query_text.strip()}%"
        stmt = select(ProcessInfo).where(
            ProcessInfo.is_active == True,
            or_(
                ProcessInfo.process_code.ilike(term),
                ProcessInfo.title.ilike(term),
                ProcessInfo.stage.ilike(term),
                ProcessInfo.keywords.ilike(term),
                ProcessInfo.instructions.ilike(term)
            )
        ).limit(limit)

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def list_recent_or_active(self, limit: int = 15) -> Sequence[ProcessInfo]:
        """Lista os processos ativos recentes disponíveis para consulta."""
        stmt = select(ProcessInfo).where(ProcessInfo.is_active == True).order_by(ProcessInfo.id.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()
