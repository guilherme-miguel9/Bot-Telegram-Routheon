"""
Base Declarativa do SQLAlchemy 2.0.

Todos os modelos de dados devem herdar desta classe `Base`.
"""

from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Classe base do SQLAlchemy 2.0 ORM."""
    pass


class TimestampMixin:
    """Mixin para adicionar campos de auditoria de tempo nas tabelas (LGPD e rastreabilidade)."""
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        doc="Data e hora de criação do registro (auditoria)"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        doc="Data e hora da última atualização do registro"
    )
