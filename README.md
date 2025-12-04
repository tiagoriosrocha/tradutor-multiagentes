# Sistema Multiagentes de Tradução LaTeX com LangGraph e Ollama

Sistema completo de tradução de documentos LaTeX de português para inglês acadêmico usando múltiplos agentes inteligentes orquestrados com LangGraph e Ollama.

## Características

- 🤖 **Multiagentes**: 4 agentes especializados trabalhando em conjunto

  - **Loader Agent**: Carrega e processa arquivos LaTeX
  - **Translator Agent**: Traduz parágrafos para inglês acadêmico
  - **Reviewer Agent**: Revisa e melhora as traduções
  - **Assembler Agent**: Monta e salva o documento final

- 📊 **Orquestração com LangGraph**: Grafo estruturado para coordenar agentes
- 🦙 **Ollama**: Modelos de IA rodando localmente
- 🐍 **Python**: Implementação pura em Python
- 📝 **Processamento de LaTeX**: Preserva estrutura e comandos LaTeX
- 📋 **Testes Completos**: Testes unitários e de integração
- 📊 **Logging Detalhado**: Rastreamento completo de execução

## Estrutura do Projeto

```
traducao-multiagentes/
├── src/
│   ├── agents/              # Implementação dos agentes
│   │   ├── loader_agent.py
│   │   ├── translator_agent.py
│   │   ├── reviewer_agent.py
│   │   ├── assembler_agent.py
│   │   └── __init__.py
│   ├── graph/               # Grafo e estado compartilhado
│   │   ├── state.py
│   │   ├── translation_graph.py
│   │   └── __init__.py
│   ├── utils/               # Utilitários
│   │   ├── tex_parser.py
│   │   ├── logger.py
│   │   └── __init__.py
│   └── __init__.py
├── config/
│   └── settings.py          # Configurações da aplicação
├── data/
│   ├── input/               # Arquivos LaTeX para tradução
│   └── output/              # Arquivos traduzidos
├── tests/                   # Testes unitários e de integração
│   ├── test_translation_system.py
│   ├── test_integration.py
│   ├── conftest.py
│   └── __init__.py
├── logs/                    # Arquivos de log
├── main.py                  # Aplicação principal
├── requirements.txt         # Dependências Python
├── .env.example             # Variáveis de ambiente de exemplo
└── README.md               # Este arquivo
```

## Pré-requisitos

- Python 3.9+
- Ollama instalado e rodando localmente
- Mac (ou Linux/Windows com ajustes)

## Instalação

### 1. Clonar o Repositório

```bash
cd ~/Desktop
# O diretório já existe
cd traducao-multiagentes
```

### 2. Configurar Ambiente Python

```bash
# Criar ambiente virtual (opcional, mas recomendado)
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# ou no Windows
# venv\Scripts\activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar .env conforme necessário (opcional)
# Os valores padrão funcionam com Ollama local
```

### 5. Iniciar Ollama

```bash
# Em outro terminal
ollama serve

# Em outro terminal, fazer pull do modelo (se necessário)
ollama pull mistral
```

## Uso

### Executar o Sistema Completo

```bash
python main.py
```

O sistema irá:

1. Procurar por arquivos `.tex` em `data/input/`
2. Processar cada arquivo através dos 4 agentes
3. Salvar os arquivos traduzidos em `data/output/`

### Adicionar Arquivos para Tradução

Coloque seus arquivos LaTeX em `data/input/` com extensão `.tex`.

Exemplo de estrutura esperada:

```latex
\documentclass{article}
\begin{document}

\section{Introdução}
Este é um parágrafo em português que será traduzido.

% Mais conteúdo...

\end{document}
```

### Visualizar Resultados

Os arquivos traduzidos são salvos em `data/output/` com sufixo `_translated.tex`.

Logs detalhados estão disponíveis em `logs/translation.log`.

## Testes

### Executar Todos os Testes

```bash
pytest tests/ -v
```

## Configuração

Edite `config/settings.py` para ajustar:

- `OLLAMA_BASE_URL`: URL do servidor Ollama (padrão: `http://localhost:11434`)
- `OLLAMA_MODEL`: Modelo a ser utilizado (padrão: `mistral`)
- `BATCH_SIZE`: Tamanho do batch de processamento
- `CHUNK_SIZE`: Tamanho dos chunks de texto
- `MAX_RETRIES`: Número máximo de tentativas

Ou através de variáveis de ambiente no arquivo `.env`:

```
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
OLLAMA_TIMEOUT=300
BATCH_SIZE=5
CHUNK_SIZE=1000
MAX_RETRIES=3
LOG_LEVEL=DEBUG
```

## Fluxo de Execução

```
Arquivo LaTeX (português)
        ↓
    [LOADER AGENT]
    ├─ Carrega arquivo
    ├─ Valida estrutura LaTeX
    └─ Divide em parágrafos
        ↓
    [TRANSLATOR AGENT]
    ├─ Preserva comandos LaTeX
    ├─ Traduz cada parágrafo
    └─ Restaura comandos
        ↓
    [REVIEWER AGENT]
    ├─ Revisa conteúdo completo
    ├─ Melhora coesão
    └─ Registra notas de revisão
        ↓
    [ASSEMBLER AGENT]
    ├─ Monta documento LaTeX
    ├─ Valida estrutura
    └─ Salva no diretório de saída
        ↓
Arquivo LaTeX (inglês) ✓
```

## Exemplo de Uso Programático

```python
from src.graph import TranslationGraph, TranslationState
from src.utils import setup_logging
from datetime import datetime
from pathlib import Path

# Configurar logging
setup_logging()

# Inicializar grafo
graph = TranslationGraph()

# Criar estado inicial
state = TranslationState(
    file_path="/path/to/document.tex",
    started_at=datetime.now()
)

# Executar tradução
final_state = graph.execute("/path/to/document.tex", state)

# Acessar resultado
print(f"Status: {final_state.status}")
print(f"Arquivo de saída: {final_state.output_file_path}")
print(f"Erros: {final_state.errors}")
```
