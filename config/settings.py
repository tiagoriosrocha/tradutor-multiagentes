"""
Configurações da aplicação multiagentes de tradução LaTeX.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar as variáveis de ambiente
load_dotenv()

# Diretórios base
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Garantir que os diretórios existam
for directory in [INPUT_DIR, OUTPUT_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Configurações do Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))

# Configurações de processamento
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# Configurações de logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")
LOG_FILE = LOGS_DIR / "translation.log"

# Linguagens
SOURCE_LANGUAGE = "Portuguese"
TARGET_LANGUAGE = "Academic English"

# Prompts dos agentes
LOADER_PROMPT = """You are an agent specialized in loading and processing LaTeX files.
Your function is to:
1. Read .tex files from the input directory
2. Divide the content into paragraphs
3. Maintain the LaTeX structure and commands
4. Pass each paragraph to the translator agent"""

TRANSLATOR_PROMPT = """Translate to English academic style. Only output the translation."""

REVIEWER_PROMPT = """Improve this translation for academic English. Only output improved text."""

ASSEMBLER_PROMPT = """You are an agent specialized in assembling LaTeX documents.
Your function is to:
1. Receive the reviewed and improved chapter
2. Assemble the complete .tex file with correct formatting
3. Ensure all LaTeX commands are intact
4. Save the file to the output directory
5. Maintain the original structure and style"""