"""
Central de Configurações (Settings) em Evidência.

Este arquivo carrega as variáveis de ambiente do arquivo .env ou do sistema
e disponibiliza um objeto tipado `settings` para toda a aplicação.
Qualquer modificação de parâmetros de conexão, timeouts ou textos deve ser
refletida aqui ou no arquivo .env.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, PostgresDsn, computed_field


class Settings(BaseSettings):
    # =========================================================================
    # 🤖 1. BOT TELEGRAM
    # =========================================================================
    BOT_TOKEN: str = Field(
        default="123456789:ABCdefGHIjklMNOpqrsTUVwxyz-example",
        description="Token de autenticação do bot no Telegram (gerado via @BotFather)"
    )
    REQUIRE_ACCESS_CODE: bool = Field(
        default=True,
        description="Se True, exige que o usuário digite um código de acesso válido"
    )
    REQUIRE_LGPD_CONSENT: bool = Field(
        default=True,
        description="Se True, exige o aceite explícito dos termos LGPD para liberar consultas"
    )
    RATE_LIMIT_SECONDS: float = Field(
        default=2.0,
        description="Tempo mínimo de intervalo entre requisições (proteção anti-spam)"
    )

    # =========================================================================
    # 🗄️ 2. BANCO DE DADOS POSTGRESQL
    # =========================================================================
    POSTGRES_USER: str = Field(default="postgres", description="Usuário do PostgreSQL")
    POSTGRES_PASSWORD: str = Field(default="secret_password", description="Senha do PostgreSQL")
    POSTGRES_HOST: str = Field(default="localhost", description="Host/IP do PostgreSQL")
    POSTGRES_PORT: int = Field(default=5432, description="Porta do PostgreSQL")
    POSTGRES_DB: str = Field(default="routheon_db", description="Nome do banco de dados")

    DB_POOL_SIZE: int = Field(default=10, description="Tamanho do pool de conexões")
    DB_MAX_OVERFLOW: int = Field(default=20, description="Conexões extras temporárias no pool")
    DB_ECHO: bool = Field(
        default=False,
        description="Se True, imprime as queries SQL executadas. DEVE SER False EM PRODUÇÃO para não vazar dados nos logs!"
    )

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """Constrói a URL assíncrona do SQLAlchemy para o driver asyncpg."""
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # =========================================================================
    # 🔒 3. MENSAGENS E TEXTOS EM EVIDÊNCIA (REVISÃO FÁCIL DO USUÁRIO)
    # =========================================================================
    LGPD_POLICY_TEXT: str = Field(
        default=(
            "📋 **Termo de Consentimento e Privacidade (LGPD)**\n\n"
            "Para garantir a segurança dos dados e o cumprimento da Lei Geral de Proteção de Dados "
            "(Lei nº 13.709/2018), informamos que:\n\n"
            "1️⃣ Registramos apenas seu ID de usuário do Telegram e carimbo de data/hora para fins de auditoria e segurança.\n"
            "2️⃣ Nenhuma informação pessoal sensível é compartilhada com terceiros.\n"
            "3️⃣ Todas as consultas realizadas são monitoradas para auditoria interna e prevenção de vazamentos.\n\n"
            "Para continuar e utilizar o sistema, confirme que você leu e concorda com os termos acima."
        ),
        description="Texto exibido ao usuário solicitando aceite dos termos de privacidade"
    )

    LGPD_CONSENT_BUTTON_TEXT: str = Field(default="✅ Aceito os Termos LGPD")
    LGPD_DECLINE_BUTTON_TEXT: str = Field(default="❌ Recuso o Acesso")

    MSG_ACCESS_DENIED: str = Field(
        default="❌ **Acesso Negado.** Você não possui permissão para consultar dados ou não aceitou os termos de privacidade."
    )
    MSG_REQUEST_ACCESS_CODE: str = Field(
        default="🔑 **Autenticação Necessária**\n\nPor favor, digite seu **Código de Acesso** para liberar o uso do bot:"
    )
    MSG_ACCESS_GRANTED: str = Field(
        default="✅ **Código validado com sucesso!** Seu acesso ao sistema de consulta de processos foi liberado."
    )
    MSG_INVALID_CODE: str = Field(
        default="❌ **Código inválido, expirado ou já utilizado.** Verifique o código e tente novamente."
    )

    # =========================================================================
    # ⚙️ CONFIGURAÇÃO PYDANTIC
    # =========================================================================
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Instância global de configuração disponível para importação em todo o projeto:
# Ex: from src.config.settings import settings
settings = Settings()
