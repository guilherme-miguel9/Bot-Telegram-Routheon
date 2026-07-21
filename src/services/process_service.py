"""
Serviço de Consulta e Formatação de Processos (`process_service.py`).

[EM EVIDÊNCIA - MODIFICAÇÃO DE DADOS APRESENTADOS]
Este arquivo contém a lógica que retira os dados do banco e organiza o visual
das mensagens enviadas no Telegram.
Se você quiser ocultar campos, mudar emojis ou adicionar notas extras nos
processos, edite o método `format_process_card` abaixo!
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
                f"🔍 **Nenhum processo encontrado** para o termo: `{query_text}`.\n\n"
                "💡 *Dica:* Verifique o código (ex: `PROC-101`) ou tente buscar por palavras-chave do título."
            )

        formatted_cards = [self.format_process_card(proc) for proc in results]
        header = f"📊 **Resultados da Consulta (`{query_text}`) - {len(results)} processo(s):**\n"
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
        [MODIFIQUE AQUI PARA ALTERAR COMO OS DADOS DO BANCO APARECEM NO TELEGRAM]
        Formata o registro do PostgreSQL em um card limpo e profissional.
        """
        stage_emoji = "🔄" if proc.stage.lower() == "em andamento" else "✅" if proc.stage.lower() == "concluído" else "⚡"
        
        card = (
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📌 **Código:** `{proc.process_code}`\n"
            f"🏷️ **Título:** {proc.title}\n"
            f"🚦 **Etapa/Status:** {stage_emoji} `{proc.stage}`\n"
            f"📋 **Instruções:**\n{proc.instructions}\n"
        )
        
        if detailed and proc.updated_at:
            card += f"\n📅 *Última atualização no banco:* `{proc.updated_at.strftime('%d/%m/%Y %H:%M')}`\n"
            
        return card
