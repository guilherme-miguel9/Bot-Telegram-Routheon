"""
Logger Seguro com Filtro de Privacidade (LGPD).

Este módulo configura um logger estruturado (`structlog` / `logging`) dotado
de um processador automático que intercepta cada registro de log, executando
a sanitização para garantir que dados pessoais sensíveis (PII) nunca sejam
gravados no console ou arquivos de log em texto claro.
"""

import logging
import sys
from typing import Any
import structlog
from src.utils.sanitizers import sanitize_dict


def lgpd_log_sanitizer(logger: Any, method_name: str, event_dict: dict[str, Any]) -> dict[str, Any]:
    """
    Processador do structlog que intercepta o evento de log e higieniza chaves e strings.
    """
    return sanitize_dict(event_dict)


def setup_logger() -> structlog.BoundLogger:
    """
    Configura o logging do sistema utilizando `structlog` com sanitização LGPD ativa.
    """
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            lgpd_log_sanitizer,  # Interceptador de Segurança LGPD
            structlog.dev.ConsoleRenderer(colors=True)
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True
    )

    return structlog.get_logger()


# Instância do logger seguro para ser utilizada nos módulos da aplicação:
# Ex: from src.utils.logger import logger
logger = setup_logger()
