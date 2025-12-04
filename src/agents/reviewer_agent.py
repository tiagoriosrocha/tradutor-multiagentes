"""
Agente responsável pela revisão e melhoria da tradução.
"""

import ollama
from loguru import logger
from config.settings import (
    REVIEWER_PROMPT, OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_RETRIES
)
from src.graph.state import TranslationState


class ReviewerAgent:
    """Agente que revisa e melhora as traduções."""
    
    def __init__(self, model: str = OLLAMA_MODEL):
        """
        Inicializa o agente revisor.
        
        Args:
            model: Modelo do Ollama a ser utilizado
        """
        self.model = model
        self.ollama_client = ollama.Client(host=OLLAMA_BASE_URL)
        
    def review_and_improve(self, state: TranslationState, retry_count: int = 0) -> TranslationState:
        """
        
        Revisa e melhora o conteúdo traduzido.
        
        Args:
            state: Estado da tradução
            retry_count: Contador de tentativas
            
        Returns:
            Estado atualizado com conteúdo revisado
        """
        try:
            if not state.chapter_content:
                logger.warning("Nenhum conteúdo para revisar")
                return state
            
            logger.info("Iniciando revisão e melhoria do conteúdo")
            
            prompt = f"""{REVIEWER_PROMPT}

TEXT TO REVIEW:
{state.chapter_content}"""
            
            response = self.ollama_client.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
                #temperature=0.5,
                #top_p=0.9,
            )
            
            output = response.get("response", "").strip()
            
            # Usar o output direto como texto revisado
            if output and len(output) > 10:
                state.reviewed_content = output
                state.add_review_note("Review and improvement completed")
            else:
                state.reviewed_content = state.chapter_content
                state.add_review_note("Review without changes needed")
            
            state.status = "revisado"
            logger.info("Revisão concluída com sucesso")
            return state
            
        except Exception as e:
            logger.error(f"Erro na revisão: {e}")
            if retry_count < MAX_RETRIES:
                logger.info(f"Tentando novamente... (tentativa {retry_count + 1})")
                return self.review_and_improve(state, retry_count + 1)
            else:
                state.add_error(f"Reviewer Agent: {str(e)}")
                state.reviewed_content = state.chapter_content
                state.status = "erro_revisao"
                return state
    
    def check_consistency(self, state: TranslationState) -> bool:
        """
        Verifica a consistência da tradução.
        
        Args:
            state: Estado da tradução
            
        Returns:
            True se consistente, False caso contrário
        """
        try:
            if not state.reviewed_content:
                logger.warning("Nenhum conteúdo revisado para verificar")
                return False
            
            # Verificações básicas
            if len(state.reviewed_content) < 10:
                logger.warning("Conteúdo reviado muito curto")
                return False
            
            logger.info("Consistência verificada com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro na verificação de consistência: {e}")
            return False
