"""
Serviço de Autenticação e Segurança (`auth_service.py`).

Centraliza as regras de liberação de acesso de cada usuário, verificando:
1. Se a exigência de código está ativa e se o usuário está autorizado.
2. Se a exigência de LGPD está ativa e se o usuário consentiu.
"""

from enum import Enum
from sqlalchemy.ext.asyncio import AsyncSession
from src.config.settings import settings
from src.repositories.user_repository import UserRepository


class AuthState(Enum):
    AUTHORIZED = "AUTHORIZED"
    NEEDS_LGPD = "NEEDS_LGPD"
    NEEDS_ACCESS_CODE = "NEEDS_ACCESS_CODE"
    DENIED = "DENIED"


class AuthService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def check_user_access_state(self, telegram_id: int) -> AuthState:
        """
        Determina o estado atual do usuário em relação à segurança e LGPD.
        """
        user = await self.repo.get_or_create_user(telegram_id)

        # 1. Verifica consentimento LGPD primeiro
        if settings.REQUIRE_LGPD_CONSENT and not user.has_consented_lgpd:
            return AuthState.NEEDS_LGPD

        # 2. Verifica Código de Acesso
        if settings.REQUIRE_ACCESS_CODE and not user.is_authorized:
            return AuthState.NEEDS_ACCESS_CODE

        return AuthState.AUTHORIZED

    async def process_code_submission(self, telegram_id: int, code_text: str) -> tuple[bool, str]:
        """
        Processa a digitação do código de acesso enviada pelo usuário no Telegram.
        """
        return await self.repo.validate_and_apply_access_code(telegram_id, code_text)

    async def process_lgpd_decision(self, telegram_id: int, consented: bool) -> bool:
        """
        Registra a decisão de aceite ou recusa do termo LGPD.
        """
        await self.repo.register_lgpd_consent(telegram_id, consented)
        return consented
