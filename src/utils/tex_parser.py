"""
Utilitários para manipulação de arquivos LaTeX.
"""

import re
from pathlib import Path
from typing import List, Tuple
from loguru import logger


class TexParser:
    """Parser para arquivos LaTeX."""
    
    # Padrões para detectar estruturas LaTeX
    COMMAND_PATTERN = r'\\[a-zA-Z]+(?:\[[^\]]*\])?(?:\{[^}]*\})?'
    ENVIRONMENT_PATTERN = r'\\begin\{[^}]+\}.*?\\end\{[^}]+\}'
    COMMENT_PATTERN = r'%.*?$'
    
    def __init__(self, file_path: str | Path):
        """
        Inicializa o parser com um arquivo LaTeX.
        
        Args:
            file_path: Caminho do arquivo .tex
        """
        self.file_path = Path(file_path)
        self.content = self._load_file()
        self.original_commands = []
        
    def _load_file(self) -> str:
        """Carrega o conteúdo do arquivo."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Arquivo não encontrado: {self.file_path}")
            raise
        except Exception as e:
            logger.error(f"Erro ao ler arquivo: {e}")
            raise
    
    def extract_preamble(self) -> str:
        """Extrai o preâmbulo do documento LaTeX."""
        match = re.search(r'\\begin\{document\}', self.content)
        if match:
            return self.content[:match.start()]
        return ""
    
    def extract_body(self) -> str:
        """Extrai o corpo do documento LaTeX."""
        match = re.search(r'\\begin\{document\}(.*?)\\end\{document\}', 
                         self.content, re.DOTALL)
        if match:
            return match.group(1).strip()
        return self.content
    
    def split_into_paragraphs(self) -> List[str]:
        """
        Divide o conteúdo em parágrafos.
        
        Returns:
            Lista de parágrafos
        """
        body = self.extract_body()
        
        # Remove linhas em branco extras
        paragraphs = []
        current_paragraph = []
        
        for line in body.split('\n'):
            line = line.rstrip()
            
            # Pula linhas vazias que separam parágrafos
            if not line:
                if current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
            else:
                # Ignora comentários
                if not line.strip().startswith('%'):
                    current_paragraph.append(line)
        
        # Adiciona o último parágrafo
        if current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
        
        logger.info(f"Documento dividido em {len(paragraphs)} parágrafos")
        return paragraphs
    
    def preserve_latex_commands(self, text: str) -> Tuple[str, List[Tuple[str, str]]]:
        """
        Preserva comandos LaTeX durante a tradução.
        
        Args:
            text: Texto que pode conter comandos LaTeX
            
        Returns:
            Tupla com (texto sem comandos, lista de (placeholder, comando))
        """
        commands = []
        clean_text = text
        
        # Encontra todos os comandos LaTeX
        for i, match in enumerate(re.finditer(self.COMMAND_PATTERN, text)):
            placeholder = f"__LATEX_COMMAND_{i}__"
            commands.append((placeholder, match.group()))
            clean_text = clean_text.replace(match.group(), placeholder, 1)
        
        return clean_text, commands
    
    def restore_latex_commands(self, text: str, commands: List[Tuple[str, str]]) -> str:
        """
        Restaura comandos LaTeX após a tradução.
        
        Args:
            text: Texto com placeholders
            commands: Lista de (placeholder, comando)
            
        Returns:
            Texto com comandos restaurados
        """
        restored_text = text
        for placeholder, command in commands:
            restored_text = restored_text.replace(placeholder, command)
        
        return restored_text


def load_tex_file(file_path: str | Path) -> str:
    """Carrega um arquivo .tex."""
    parser = TexParser(file_path)
    return parser.content


def save_tex_file(file_path: str | Path, content: str) -> None:
    """Salva conteúdo em um arquivo .tex."""
    try:
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Arquivo salvo: {file_path}")
    except Exception as e:
        logger.error(f"Erro ao salvar arquivo: {e}")
        raise
