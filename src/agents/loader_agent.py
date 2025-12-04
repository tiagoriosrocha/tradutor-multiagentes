"""
Agente responsável por carregar e processar arquivos LaTeX.
"""

from pathlib import Path
from typing import List
import ollama
from loguru import logger
from config.settings import (
    INPUT_DIR, LOADER_PROMPT, OLLAMA_BASE_URL, OLLAMA_MODEL
)
from src.utils import TexParser
from src.graph.state import TranslationState


class LoaderAgent:
    """Agente que carrega e processa arquivos LaTeX."""
    
    def __init__(self, model: str = OLLAMA_MODEL):
        """
        Inicializa o agente carregador.
        
        Args:
            model: Modelo do Ollama a ser utilizado
        """
        self.model = model
        self.ollama_client = ollama.Client(host=OLLAMA_BASE_URL)
        
    def get_tex_files(self, directory: str | Path = INPUT_DIR) -> List[Path]:
        """
        Obtém todos os arquivos .tex do diretório.
        
        Args:
            directory: Diretório de entrada
            
        Returns:
            Lista de caminhos de arquivos .tex
        """
        directory = Path(directory)
        tex_files = list(directory.glob("*.tex"))
        logger.info(f"Encontrados {len(tex_files)} arquivos .tex")
        return tex_files
    
    def process_file(self, file_path: str | Path, state: TranslationState) -> TranslationState:
        """
        Processa um arquivo LaTeX.
        
        Args:
            file_path: Caminho do arquivo
            state: Estado da tradução
            
        Returns:
            Estado atualizado
        """
        try:
            file_path = Path(file_path)
            logger.info(f"Processando arquivo: {file_path.name}")
            
            # Carregar e fazer parser do arquivo
            parser = TexParser(file_path)
            state.file_name = file_path.name
            state.file_path = str(file_path)
            state.original_content = parser.content
            state.preamble = parser.extract_preamble()
            
            # Dividir em parágrafos
            paragraphs = parser.split_into_paragraphs()
            state.original_paragraphs = paragraphs
            
            state.status = "carregado"
            logger.info(f"Arquivo carregado: {len(paragraphs)} parágrafos identificados")
            
            return state
            
        except Exception as e:
            logger.error(f"Erro ao processar arquivo: {e}")
            state.add_error(f"Loader Agent: {str(e)}")
            state.status = "erro"
            raise
    
    def validate_tex_structure(self, state: TranslationState) -> bool:
        """
        Valida a estrutura do arquivo LaTeX.
        
        Args:
            state: Estado da tradução
            
        Returns:
            True se válido, False caso contrário
        """
        try:
            if not state.original_paragraphs:
                logger.warning("Nenhum parágrafo encontrado")
                return False
            
            if not state.preamble:
                logger.warning("Preâmbulo não encontrado")
                return False
            
            logger.info("Estrutura LaTeX validada com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro na validação: {e}")
            return False
