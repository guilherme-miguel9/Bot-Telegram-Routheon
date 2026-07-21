"""
Modelo ORM para Códigos de Acesso (`access_codes`).

Controla os códigos que permitem a liberação dos usuários no bot.
Pode ser configurado para códigos de uso único, uso múltiplo (com limite)
ou códigos permanentes por setor/empresa.
"""

from typing import Optional
from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from src.database.base import Base, TimestampMixin


class AccessCode(Base, TimestampMixin):
    """Tabela de códigos de autorização para o bot Telegram."""
    __tablename__ = "access_codes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
        doc="Código alfanumérico que o usuário digita no bot"
    )

    description: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        doc="Descrição ou setor associado ao código (ex: 'Operadores Turno A')"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        doc="Permite desativar um código instantaneamente sem deletar do histórico"
    )

    max_uses: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        doc="Número máximo de vezes que este código pode ser ativado (None = ilimitado)"
    )

    used_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        doc="Quantidade de usuários que já utilizaram este código"
    )

    def __repr__(self) -> str:
        return f"<AccessCode(code='{self.code}', active={self.is_active}, used={self.used_count})>"
