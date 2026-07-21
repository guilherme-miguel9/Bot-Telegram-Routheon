"""
Modelo ORM para Informações de Processos (`process_info`).

[EM EVIDÊNCIA - ÁREA DE MODIFICAÇÃO FÁCIL PARA O USUÁRIO]
Este modelo representa as informações e status do processo que estão
armazenadas no banco de dados PostgreSQL.
Se a estrutura de colunas do seu banco de processo for diferente (ex: nomes
de colunas em outra tabela ou mais campos como 'setor', 'prioridade', 'prazo'),
você pode ajustar os atributos `mapped_column` abaixo para refletir exatamente
a sua tabela no PostgreSQL.
"""

from typing import Optional
from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from src.database.base import Base, TimestampMixin


class ProcessInfo(Base, TimestampMixin):
    """
    Tabela de consulta de Informações de Processos.
    Ajuste as colunas e nomes de tabela conforme a realidade do seu PostgreSQL.
    """
    __tablename__ = "process_info"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Código ou identificador de busca rápida do processo (ex: "PROC-102", "ROTA-A1")
    process_code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
        doc="Código ou número identificador do processo para consulta pelo bot"
    )

    # Título ou nome do processo/rota
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        doc="Título ou denominação descritiva do processo"
    )

    # Etapa atual do processo ou categoria (ex: 'Em Andamento', 'Concluído', 'Inspeção')
    stage: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="Ativo",
        index=True,
        doc="Etapa, fase ou status operacional do processo"
    )

    # Instruções detalhadas, observações técnicas ou resumo que será enviado no Telegram
    instructions: Mapped[Text] = mapped_column(
        Text,
        nullable=False,
        doc="Instruções técnicas, orientações de roteamento ou dados de retorno do processo"
    )

    # Palavras-chave adicionais para busca por termos no Telegram (opcional)
    keywords: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        doc="Palavras-chave separadas por vírgula para buscas mais flexíveis"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        doc="Indica se a informação deste processo está visível para consulta"
    )

    def __repr__(self) -> str:
        return f"<ProcessInfo(code='{self.process_code}', title='{self.title}', stage='{self.stage}')>"
