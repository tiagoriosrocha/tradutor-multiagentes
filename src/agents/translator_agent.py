"""
Agente responsável pela tradução de parágrafos.
"""

from typing import Dict, List
import ollama
from loguru import logger
from config.settings import (
    TRANSLATOR_PROMPT, OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_RETRIES
)
from src.utils import TexParser
from src.graph.state import TranslationState


class TranslatorAgent:
    """Agente que traduz parágrafos de português para inglês acadêmico."""
    
    def __init__(self, model: str = OLLAMA_MODEL):
        """
        Inicializa o agente tradutor.
        
        Args:
            model: Modelo do Ollama a ser utilizado
        """
        self.model = model
        self.ollama_client = ollama.Client(host=OLLAMA_BASE_URL)
        self.tex_parser = TexParser.__new__(TexParser)
        
    def translate_paragraph(self, paragraph: str, retry_count: int = 0) -> Dict[str, str]:
        """
        Traduz um parágrafo de português para inglês acadêmico.
        
        Args:
            paragraph: Parágrafo em português
            retry_count: Contador de tentativas
            
        Returns:
            Dicionário com original e tradução
        """
        try:
            # Preservar comandos LaTeX
            clean_text, commands = self.tex_parser.preserve_latex_commands(paragraph)
            
            prompt = f"""{TRANSLATOR_PROMPT}

TEXT:
{clean_text}"""
            
            logger.debug(f"Enviando para tradução: {clean_text[:100]}...")
            
            response = self.ollama_client.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
                #temperature=0.3,
                #top_p=0.9,
            )
            
            translated = response.get("response", "").strip()
            
            # Restaurar comandos LaTeX
            if commands:
                translated = self.tex_parser.restore_latex_commands(translated, commands)
            
            logger.debug(f"Tradução realizada: {translated[:100]}...")
            
            return {
                "original": paragraph,
                "translated": translated,
                "commands_preserved": len(commands)
            }
            
        except Exception as e:
            logger.error(f"Erro na tradução: {e}")
            if retry_count < MAX_RETRIES:
                logger.info(f"Tentando novamente... (tentativa {retry_count + 1})")
                return self.translate_paragraph(paragraph, retry_count + 1)
            else:
                return {
                    "original": paragraph,
                    "translated": f"[ERRO NA TRADUÇÃO: {str(e)}]",
                    "error": True
                }
    
    def translate_chapter(self, state: TranslationState) -> TranslationState:
        """
        Traduz todos os parágrafos de um capítulo.
        
        Args:
            state: Estado da tradução
            
        Returns:
            Estado atualizado com parágrafos traduzidos
        """
        try:
            logger.info(f"Iniciando tradução de {len(state.original_paragraphs)} parágrafos")
            
            translated_paragraphs = []
            for i, paragraph in enumerate(state.original_paragraphs):
                logger.info(f"Traduzindo parágrafo {i + 1}/{len(state.original_paragraphs)}")
                
                result = self.translate_paragraph(paragraph)
                translated_paragraphs.append(result)
            
            state.translated_paragraphs = translated_paragraphs
            
            # Montar o conteúdo do capítulo traduzido
            chapter_content = "\n\n".join([
                p.get("translated", p.get("original", ""))
                for p in translated_paragraphs
            ])
            state.chapter_content = chapter_content
            state.status = "traduzido"
            
            logger.info(f"Tradução concluída: {len(translated_paragraphs)} parágrafos")
            return state
            
        except Exception as e:
            logger.error(f"Erro ao traduzir capítulo: {e}")
            state.add_error(f"Translator Agent: {str(e)}")
            state.status = "erro"
            raise
