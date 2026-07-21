"""
Serviço de Consulta e Formatação de Processos (`process_service.py`).

Este arquivo contém a lógica que extrai os dados do banco e organiza a exibição
das mensagens enviadas no Telegram sem o uso de símbolos ou emojis.
"""

from typing import Optional, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.process_info import ProcessInfo
from src.repositories.process_repository import ProcessRepository


class ProcessService:
    def __init__(self, session: AsyncSession):
        self.repo = ProcessRepository(session)

    async def search_and_format(self, query_text: str) -> tuple[int, str]:
        """
        Busca processos pelo termo informado e retorna a contagem junto
        com a resposta formatada em Markdown para o Telegram.
        """
        results = await self.repo.search_processes(query_text, limit=8)
        if not results:
            return 0, (
                f"Nenhum processo encontrado para o termo especificado: `{query_text}`.\n\n"
                "Dica: Verifique o código informando corretamente (exemplo: `PROC-101`) ou tente buscar por palavras-chave presentes no título."
            )

        formatted_cards = [self.format_process_card(proc) for proc in results]
        header = f"Resultados da Consulta (`{query_text}`) - {len(results)} processo(s) localizado(s):\n"
        return len(results), header + "\n" + "\n".join(formatted_cards)

    async def get_details_by_code(self, process_code: str) -> Optional[str]:
        """Obtém detalhes completos de um processo específico pelo seu código."""
        proc = await self.repo.get_by_code(process_code)
        if not proc:
            return None
        return self.format_process_card(proc, detailed=True)

    @staticmethod
    def format_process_card(proc: ProcessInfo, detailed: bool = False) -> str:
        """
        Formata o registro do PostgreSQL em um card técnico e sem símbolos.
        """
        card = (
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"Código: `{proc.process_code}`\n"
            f"Título: {proc.title}\n"
            f"Etapa/Status: `{proc.stage}`\n"
            f"Instruções:\n{proc.instructions}\n"
        )
        
        if detailed and proc.updated_at:
            card += f"\nÚltima atualização no banco: `{proc.updated_at.strftime('%d/%m/%Y %H:%M')}`\n"
            
        return card
