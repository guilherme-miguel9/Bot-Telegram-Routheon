"""
Repositório de Usuários e Códigos de Acesso (`user_repository.py`).

Isola a comunicação com o PostgreSQL para validar acesso, aceites de termos
LGPD e checagem de limites de uso de códigos.
"""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.user import User
from src.models.access_code import AccessCode
from src.utils.logger import logger
from src.utils.sanitizers import mask_telegram_id, mask_access_code


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Busca um usuário no banco através do ID do Telegram."""
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create_user(self, telegram_id: int) -> User:
        """Obtém o usuário existente ou cria um novo registro de auditoria inicial."""
        user = await self.get_by_telegram_id(telegram_id)
        if not user:
            user = User(
                telegram_id=telegram_id,
                has_consented_lgpd=False,
                is_authorized=False
            )
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            logger.info("Novo registro de auditoria de usuário criado", telegram_id=mask_telegram_id(telegram_id))
        return user

    async def register_lgpd_consent(self, telegram_id: int, consented: bool = True) -> User:
        """Registra o aceite explícito dos termos de privacidade (LGPD)."""
        user = await self.get_or_create_user(telegram_id)
        user.has_consented_lgpd = consented
        if consented:
            user.consented_at = datetime.now(timezone.utc)
        await self.session.commit()
        await self.session.refresh(user)
        logger.info(
            "Atualização de consentimento LGPD registrada",
            telegram_id=mask_telegram_id(telegram_id),
            consented=consented
        )
        return user

    async def validate_and_apply_access_code(self, telegram_id: int, code_input: str) -> tuple[bool, str]:
        """
        Verifica se o código digitado existe na tabela `access_codes`, está ativo e não ultrapassou
        o limite máximo de usos. Se for válido, autoriza o usuário e incrementa o contador.
        """
        clean_code = code_input.strip()
        stmt = select(AccessCode).where(AccessCode.code == clean_code)
        result = await self.session.execute(stmt)
        access_code = result.scalar_one_or_none()

        if not access_code:
            logger.warning("Tentativa de uso de código inexistente", telegram_id=mask_telegram_id(telegram_id), code=mask_access_code(clean_code))
            return False, "Código inválido ou inexistente."

        if not access_code.is_active:
            logger.warning("Tentativa de uso de código inativo", telegram_id=mask_telegram_id(telegram_id), code=mask_access_code(clean_code))
            return False, "Este código foi desativado."

        if access_code.max_uses is not None and access_code.used_count >= access_code.max_uses:
            logger.warning("Tentativa de uso de código esgotado", telegram_id=mask_telegram_id(telegram_id), code=mask_access_code(clean_code))
            return False, "Este código já atingiu o limite máximo de utilizações."

        # Autoriza o usuário e incrementa contador do código
        user = await self.get_or_create_user(telegram_id)
        user.is_authorized = True
        user.access_code_used = clean_code
        access_code.used_count += 1

        await self.session.commit()
        logger.info("Usuário autorizado com sucesso via código de acesso", telegram_id=mask_telegram_id(telegram_id), code=mask_access_code(clean_code))
        return True, "Acesso concedido com sucesso!"
