"""
Utilitários para logging da aplicação.
"""

import sys
from pathlib import Path
from loguru import logger
from config.settings import LOG_LEVEL, LOG_FILE


def setup_logging():
    """Configura o sistema de logging."""
    
    # Remove o handler padrão
    logger.remove()
    
    # Adiciona handler para console
    logger.add(
        sys.stdout,
        level=LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    
    # Adiciona handler para arquivo
    logger.add(
        str(LOG_FILE),
        level=LOG_LEVEL,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="500 MB",
        retention="10 days"
    )
    
    logger.info("Sistema de logging inicializado")
