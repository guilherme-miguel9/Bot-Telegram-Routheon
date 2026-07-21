"""
Modelo ORM de Usuário (Auditoria e Autorização - LGPD).

Armazena apenas o identificador numérico do Telegram e o status de permissão
e consentimento dos termos de privacidade. NENHUM DADO PESSOAL (nome, telefone,
ou endereço) é retido para garantir conformidade estrita com a LGPD e minimização
de dados.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import BigInteger, Boolean, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column
from src.database.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """Tabela `users` para controle de acesso ao bot."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    # ID numérico único do usuário no Telegram (BigInteger pois excede o limite de Integer)
    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        index=True,
        nullable=False,
        doc="Identificador numérico do Telegram do usuário"
    )

    # Status de autorização e consentimento LGPD
    has_consented_lgpd: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        doc="Indica se o usuário aceitou os termos de privacidade LGPD"
    )
    consented_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        doc="Data/hora exata em que o termo LGPD foi aceito (auditoria)"
    )

    is_authorized: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        doc="Indica se o usuário digitou um código de acesso válido e está liberado"
    )
    access_code_used: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        doc="Código de acesso que o usuário utilizou para se autenticar"
    )

    def __repr__(self) -> str:
        return (
            f"<User(telegram_id={self.telegram_id}, "
            f"authorized={self.is_authorized}, lgpd={self.has_consented_lgpd})>"
        )
