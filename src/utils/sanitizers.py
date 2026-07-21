"""
Utilitários de Sanitização e Mascaramento (LGPD - Zero Vazamento em Logs).

Funções projetadas para mascarar identificadores pessoais (PII), IDs de usuários,
códigos de acesso e textos sensíveis antes que sejam registrados no sistema de logs.
"""

import re
from typing import Any


def mask_telegram_id(telegram_id: int | str | None) -> str:
    """
    Mascara um ID do Telegram para que não seja exposto integralmente no log.
    Ex: 123456789 -> '12345****'
    """
    if not telegram_id:
        return "[UNKNOWN]"
    tid_str = str(telegram_id)
    if len(tid_str) <= 4:
        return "****"
    return f"{tid_str[:5]}****"


def mask_access_code(code: str | None) -> str:
    """
    Mascara um código de acesso digitado pelo usuário.
    Ex: 'ROUTHEON-2026-XYZ' -> 'ROUTH********'
    """
    if not code:
        return "[EMPTY]"
    if len(code) <= 3:
        return "***"
    return f"{code[:3]}***{code[-1]}" if len(code) > 5 else f"{code[:2]}***"


def mask_phone(phone: str | None) -> str:
    """Mascara número de telefone para não violar a LGPD no log."""
    if not phone:
        return "[NONE]"
    clean = re.sub(r"\D", "", phone)
    if len(clean) < 8:
        return "********"
    return f"+** (**) ****-{clean[-4:]}"


def sanitize_dict(data: dict[str, Any]) -> dict[str, Any]:
    """
    Percorre um dicionário (ex: payload de evento ou parâmetros de log)
    e aplica mascaramento automático para chaves sensíveis conhecidas.
    """
    sensitive_keys = {
        "token", "bot_token", "password", "senha", "secret",
        "access_code", "code", "codigo", "authorization",
        "phone", "telefone", "celular", "cpf", "rg", "documento",
        "telegram_id", "user_id", "chat_id"
    }

    sanitized = {}
    for key, value in data.items():
        key_lower = key.lower()
        if any(sk in key_lower for sk in sensitive_keys):
            if "id" in key_lower and isinstance(value, (int, str)):
                sanitized[key] = mask_telegram_id(value)
            elif any(k in key_lower for k in ("code", "codigo", "token", "password", "senha", "secret")):
                sanitized[key] = mask_access_code(str(value))
            elif any(k in key_lower for k in ("phone", "telefone", "celular")):
                sanitized[key] = mask_phone(str(value))
            else:
                sanitized[key] = "[REDACTED_LGPD]"
        elif isinstance(value, dict):
            sanitized[key] = sanitize_dict(value)
        else:
            sanitized[key] = value
    return sanitized
