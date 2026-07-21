# Bot-Telegram-Routheon

Sistema de consulta automatizada e segura de informações de processos via Telegram, desenvolvido sob arquitetura assíncrona orientada a objetos com estrita conformidade às diretrizes de segurança da informação e à Lei Geral de Proteção de Dados (LGPD).

---

## Visão Geral e Arquitetura

O projeto adota uma arquitetura em camadas desacopladas (Clean Architecture adaptada para microserviços e bots assíncronos), separando responsabilidades de interface, lógica de negócio e persistência de dados:

```
src/
├── config/              # Central de configurações tipadas e validáveis (pydantic-settings)
├── database/            # Gerenciamento do pool de conexões assíncronas do PostgreSQL
├── models/              # Modelos relacionais do banco de dados (SQLAlchemy 2.0 ORM)
├── repositories/        # Camada de acesso a dados e consultas parametrizadas
├── services/            # Lógica de negócio, autorização e formatação de processos
├── bot/
│   ├── middlewares/     # Interceptadores de segurança, banco e logging (LGPD)
│   ├── handlers/        # Roteamento e processamento dos comandos recebidos
│   └── keyboards/       # Construtores de teclados e menus interativos
└── utils/               # Utilitários de sanitização de logs e mascaramento de PII
```

### Tecnologias Principais
* **Linguagem:** Python 3.11+
* **Framework Telegram:** Aiogram 3.x (100% assíncrono)
* **Banco de Dados:** PostgreSQL (Driver `asyncpg`)
* **ORM e Migrações:** SQLAlchemy 2.0 Async + Alembic
* **Gestão de Configuração:** Pydantic Settings V2
* **Logging:** Structlog (com interceptação de dados pessoais)

---

## Diretrizes de Segurança e Conformidade (LGPD)

A segurança dos dados corporativos e a privacidade dos operadores constituem pilares fundamentais deste sistema:

1. **Zero Vazamento de Dados Sensíveis em Logs (PII Sanitizing):**
   O sistema implementa middlewares e processadores de log customizados que mascaram identificadores numéricos (`telegram_id`), senhas, chaves de API, telefones e códigos de acesso. Nenhuma informação pessoal ou conteúdo sensível de processo é gravado em texto claro no console ou em arquivos de log.

2. **Autenticação e Controle de Acesso por Código:**
   A interação com o banco de dados é restrita a usuários previamente validados via código de acesso. Tentativas de consulta realizadas por usuários não autorizados são bloqueadas no nível do middleware antes de atingirem a camada de dados.

3. **Minimização de Dados Retidos:**
   A tabela de usuários armazena estritamente os identificadores de auditoria necessários (`telegram_id` numérico, status de consentimento e timestamp de liberação), não coletando nomes, contatos ou dados demográficos.

4. **Prevenção contra Injeção de SQL:**
   Todas as consultas, filtros e buscas de processos são construídas através do ORM com vinculação de parâmetros parametrizada nativa (`paramstyle`), eliminando riscos de vulnerabilidade por injeção SQL.

---

## Configuração do Ambiente e Instalação

### Requisitos Prévios
* Python 3.11 ou superior
* Servidor PostgreSQL ativo (versão 13+)

### 1. Instalação das Dependências
Clone o repositório e instale os pacotes requeridos através de um ambiente virtual:

```bash
python -m venv venv
# No Linux/macOS: source venv/bin/activate
# No Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Parametrização e Variáveis de Ambiente
Copie o modelo de variáveis para o arquivo operacional de ambiente:

```bash
cp .env.example .env
```

Edite o arquivo `.env` para informar as credenciais do seu ambiente. Todas as variáveis críticas (timeouts, senhas de banco, token de bot e textos de consentimento) estão centralizadas e declaradas em `src/config/settings.py` para fácil auditoria e ajuste.

### 3. Migrações e Inicialização do Banco de Dados
Para criar ou atualizar a estrutura de tabelas no PostgreSQL via Alembic:

```bash
alembic upgrade head
```

*(Nota: Na inicialização de desenvolvimento via `src/main.py`, o sistema verifica automaticamente a conectividade e inicializa as estruturas base do ORM).*

---

## Execução do Serviço

Para iniciar o serviço de escuta e processamento de eventos do Telegram:

```bash
python -m src.main
```

---

## Governança de Código e Padrões Git

O repositório adota o padrão de commits semânticos (**Conventional Commits**):

* `feat:` Adição de novas funcionalidades ou rotas
* `fix:` Correção de anomalias ou bugs
* `docs:` Atualizações em documentação técnica
* `refactor:` Alterações de código estruturais sem impacto funcional
* `style:` Ajustes de formatação e linting
* `chore:` Manutenções de pacotes, builds ou infraestrutura

O fluxo principal de desenvolvimento deve ser realizado em branches específicas (`feat/...` ou `fix/...`), mantendo a branch `main` protegida e estável para ambientes de produção.
