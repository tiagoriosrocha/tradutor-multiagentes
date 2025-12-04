"""
Agente responsável pela montagem e salvamento do arquivo LaTeX final.
"""

from pathlib import Path
from datetime import datetime
import ollama
from loguru import logger
from config.settings import (
    OUTPUT_DIR, ASSEMBLER_PROMPT, OLLAMA_BASE_URL, OLLAMA_MODEL, MAX_RETRIES
)
from src.utils import save_tex_file
from src.graph.state import TranslationState


class AssemblerAgent:
    """Agente que monta e salva o arquivo LaTeX traduzido."""
    
    def __init__(self, model: str = OLLAMA_MODEL):
        """
        Inicializa o agente montador.
        
        Args:
            model: Modelo do Ollama a ser utilizado
        """
        self.model = model
        self.ollama_client = ollama.Client(host=OLLAMA_BASE_URL)
        
    def assemble_document(self, state: TranslationState, retry_count: int = 0) -> TranslationState:
        """
        Monta o documento LaTeX completo com o conteúdo traduzido.
        
        Args:
            state: Estado da tradução
            retry_count: Contador de tentativas
            
        Returns:
            Estado atualizado com documento montado
        """
        try:
            if not state.preamble or not state.reviewed_content:
                logger.error("Preâmbulo ou conteúdo revisado não disponível")
                raise ValueError("Dados necessários não disponíveis")
            
            logger.info("Iniciando montagem do documento LaTeX")
            
            # Montar o documento final
            final_content = f"""{state.preamble}

\\begin{{document}}

{state.reviewed_content}

\\end{{document}}
"""
            
            state.final_content = final_content
            state.status = "montado"
            
            logger.info("Documento montado com sucesso")
            return state
            
        except Exception as e:
            logger.error(f"Erro na montagem: {e}")
            if retry_count < MAX_RETRIES:
                logger.info(f"Tentando novamente... (tentativa {retry_count + 1})")
                return self.assemble_document(state, retry_count + 1)
            else:
                state.add_error(f"Assembler Agent: {str(e)}")
                state.status = "erro_montagem"
                raise
    
    def save_document(self, state: TranslationState) -> TranslationState:
        """
        Salva o documento traduzido no diretório de saída.
        
        Args:
            state: Estado da tradução
            
        Returns:
            Estado atualizado com caminho do arquivo salvo
        """
        try:
            if not state.final_content:
                logger.error("Documento final não disponível")
                raise ValueError("Documento não montado")
            
            # Gerar nome do arquivo de saída
            original_name = Path(state.file_name).stem
            output_filename = f"{original_name}_translated.tex"
            output_path = OUTPUT_DIR / output_filename
            
            # Salvar arquivo
            save_tex_file(output_path, state.final_content)
            
            state.output_file_path = str(output_path)
            state.status = "salvo"
            state.completed_at = datetime.now()
            
            logger.info(f"Documento salvo em: {output_path}")
            return state
            
        except Exception as e:
            logger.error(f"Erro ao salvar documento: {e}")
            state.add_error(f"Assembler Agent (save): {str(e)}")
            state.status = "erro_salvamento"
            raise
    
    def validate_output(self, state: TranslationState) -> bool:
        """
        Valida o arquivo de saída.
        
        Args:
            state: Estado da tradução
            
        Returns:
            True se válido, False caso contrário
        """
        try:
            if not state.output_file_path:
                logger.warning("Caminho do arquivo não definido")
                return False
            
            output_path = Path(state.output_file_path)
            
            if not output_path.exists():
                logger.warning(f"Arquivo não encontrado: {output_path}")
                return False
            
            if output_path.stat().st_size == 0:
                logger.warning("Arquivo vazio")
                return False
            
            # Verificar se contém estrutura LaTeX básica
            with open(output_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if '\\begin{document}' not in content or '\\end{document}' not in content:
                    logger.warning("Estrutura LaTeX incompleta")
                    return False
            
            logger.info("Validação do arquivo de saída concluída com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro na validação: {e}")
            return False
