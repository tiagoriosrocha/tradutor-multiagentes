"""
Estados compartilhados entre os agentes.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class TranslationState:
    """Estado compartilhado do pipeline de tradução."""
    
    # Informações do arquivo
    file_name: str = ""
    file_path: str = ""
    
    # Conteúdo original
    original_content: str = ""
    preamble: str = ""
    original_paragraphs: List[str] = field(default_factory=list)
    
    # Tradução
    translated_paragraphs: List[Dict[str, str]] = field(default_factory=list)
    chapter_content: str = ""
    
    # Revisão
    reviewed_content: str = ""
    review_notes: List[str] = field(default_factory=list)
    
    # Montagem final
    final_content: str = ""
    output_file_path: str = ""
    
    # Metadados
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str = "iniciado"
    errors: List[str] = field(default_factory=list)
    
    def add_error(self, error: str) -> None:
        """Adiciona um erro ao registro."""
        self.errors.append(f"{datetime.now().isoformat()}: {error}")
    
    def add_review_note(self, note: str) -> None:
        """Adiciona uma nota de revisão."""
        self.review_notes.append(f"{datetime.now().isoformat()}: {note}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o estado para dicionário."""
        return {
            "file_name": self.file_name,
            "file_path": self.file_path,
            "status": self.status,
            "translated_paragraphs": len(self.translated_paragraphs),
            "review_notes": len(self.review_notes),
            "errors": self.errors,
        }
