"""
Grafo de orquestração dos agentes usando LangGraph.
"""

from typing import Literal
from langgraph.graph import StateGraph, END
from loguru import logger
from .state import TranslationState


class TranslationGraph:
    """Grafo que orquestra o fluxo de tradução."""
    
    def __init__(self):
        """Inicializa o grafo."""
        # Imports locais para evitar importação circular
        from src.agents import LoaderAgent, TranslatorAgent, ReviewerAgent, AssemblerAgent
        
        self.loader = LoaderAgent()
        self.translator = TranslatorAgent()
        self.reviewer = ReviewerAgent()
        self.assembler = AssemblerAgent()
        
        self.graph = self._build_graph()
        
    def _build_graph(self) -> StateGraph:
        """
        Constrói o grafo de estados.
        
        Returns:
            Grafo construído
        """
        graph = StateGraph(TranslationState)
        
        # Adicionar nós
        graph.add_node("loader", self.node_loader)
        graph.add_node("translator", self.node_translator)
        graph.add_node("reviewer", self.node_reviewer)
        graph.add_node("assembler", self.node_assembler)
        
        # Adicionar arestas
        graph.add_edge("loader", "translator")
        graph.add_edge("translator", "reviewer")
        graph.add_edge("reviewer", "assembler")
        graph.add_edge("assembler", END)
        
        # Definir entrada
        graph.set_entry_point("loader")
        
        logger.info("Grafo de tradução construído com sucesso")
        return graph.compile()
    
    def node_loader(self, state: TranslationState) -> TranslationState:
        """
        Nó do grafo que executa o agente carregador.
        
        Args:
            state: Estado atual
            
        Returns:
            Estado atualizado
        """
        logger.info(f"[NODE] Executando Loader para: {state.file_path}")
        return self.loader.process_file(state.file_path, state)
    
    def node_translator(self, state: TranslationState) -> TranslationState:
        """
        Nó do grafo que executa o agente tradutor.
        
        Args:
            state: Estado atual
            
        Returns:
            Estado atualizado
        """
        logger.info("[NODE] Executando Translator")
        return self.translator.translate_chapter(state)
    
    def node_reviewer(self, state: TranslationState) -> TranslationState:
        """
        Nó do grafo que executa o agente revisor.
        
        Args:
            state: Estado atual
            
        Returns:
            Estado atualizado
        """
        logger.info("[NODE] Executando Reviewer")
        return self.reviewer.review_and_improve(state)
    
    def node_assembler(self, state: TranslationState) -> TranslationState:
        """
        Nó do grafo que executa o agente montador.
        
        Args:
            state: Estado atual
            
        Returns:
            Estado atualizado
        """
        logger.info("[NODE] Executando Assembler")
        state = self.assembler.assemble_document(state)
        return self.assembler.save_document(state)
    
    def execute(self, file_path: str, initial_state: TranslationState | None = None) -> TranslationState:
        """
        Executa o grafo de tradução.
        
        Args:
            file_path: Caminho do arquivo LaTeX
            initial_state: Estado inicial (opcional)
            
        Returns:
            Estado final após execução completa
        """
        if initial_state is None:
            initial_state = TranslationState(file_path=file_path)
        else:
            initial_state.file_path = file_path
        
        logger.info(f"Iniciando execução do grafo para: {file_path}")
        
        try:
            # Executar o grafo
            result = self.graph.invoke(initial_state)
            
            # Se o resultado é um dicionário, converter para TranslationState
            if isinstance(result, dict):
                final_state = initial_state
                # Atualizar estado com valores do resultado se houver
                if 'status' in result:
                    final_state.status = result.get('status', 'concluido')
                else:
                    final_state.status = "salvo"  # Sucesso
            else:
                final_state = result
            
            logger.info(f"Grafo concluído com sucesso. Status: {final_state.status}")
            return final_state
            
        except Exception as e:
            logger.error(f"Erro na execução do grafo: {e}")
            initial_state.add_error(f"Graph execution: {str(e)}")
            initial_state.status = "erro_grafo"
            raise
