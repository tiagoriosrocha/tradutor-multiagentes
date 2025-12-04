"""
Testes de integração do sistema completo.
"""

import pytest
from pathlib import Path
from datetime import datetime
from src.utils import setup_logging
from src.graph import TranslationState, TranslationGraph
from config.settings import INPUT_DIR, OUTPUT_DIR


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Configura o ambiente de testes."""
    setup_logging()
    # Garantir que os diretórios existem
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class TestIntegrationTranslation:
    """Testes de integração do sistema de tradução."""
    
    @pytest.fixture
    def sample_tex_file(self, tmp_path):
        """Cria um arquivo LaTeX para teste de integração."""
        content = r"""
\documentclass[12pt]{article}
\usepackage[utf-8]{inputenc}
\usepackage[portuguese]{babel}

\title{Teste de Integração}
\author{Teste}
\date{2025}

\begin{document}

\maketitle

\section{Introdução}

Este é um teste de integração do sistema multiagentes de tradução.
O documento será processado através de todos os agentes do sistema.

\section{Conteúdo}

A metodologia proposta utiliza agentes especializados para cada etapa do processo.
Os agentes trabalham em conjunto para garantir a qualidade da tradução final.

\end{document}
"""
        file_path = tmp_path / "integration_test.tex"
        file_path.write_text(content, encoding='utf-8')
        return file_path
    
    def test_translation_state_lifecycle(self):
        """Testa o ciclo de vida do estado de tradução."""
        state = TranslationState(file_name="test.tex")
        
        # Estado inicial
        assert state.status == "iniciado"
        assert state.started_at is None
        
        # Simular processamento
        state.started_at = datetime.now()
        state.status = "carregado"
        assert state.status == "carregado"
        
        # Simular tradução
        state.translated_paragraphs = [
            {"original": "Teste", "translated": "Test"}
        ]
        state.status = "traduzido"
        assert len(state.translated_paragraphs) == 1
        
        # Simular revisão
        state.reviewed_content = "Revised test content"
        state.status = "revisado"
        assert state.reviewed_content == "Revised test content"
        
        # Simular montagem
        state.final_content = "Final LaTeX content"
        state.status = "montado"
        assert state.final_content == "Final LaTeX content"
        
        # Simular salvamento
        state.output_file_path = "/path/to/output.tex"
        state.status = "salvo"
        assert state.output_file_path == "/path/to/output.tex"
        
        # Finalização
        state.completed_at = datetime.now()
        assert state.completed_at is not None
    
    def test_graph_creation(self):
        """Testa criação do grafo de tradução."""
        graph = TranslationGraph()
        
        # Verificar que o grafo foi criado
        assert graph.graph is not None
        
        # Verificar que os agentes foram inicializados
        assert graph.loader is not None
        assert graph.translator is not None
        assert graph.reviewer is not None
        assert graph.assembler is not None
    
    def test_state_error_handling(self):
        """Testa tratamento de erros no estado."""
        state = TranslationState(file_name="test.tex")
        
        # Adicionar múltiplos erros
        state.add_error("Erro 1")
        state.add_error("Erro 2")
        
        assert len(state.errors) == 2
        assert "Erro 1" in state.errors[0]
        assert "Erro 2" in state.errors[1]
    
    def test_state_serialization(self):
        """Testa serialização do estado."""
        state = TranslationState(
            file_name="test.tex",
            file_path="/path/to/test.tex",
            status="processado"
        )
        
        state_dict = state.to_dict()
        
        assert state_dict["file_name"] == "test.tex"
        assert state_dict["file_path"] == "/path/to/test.tex"
        assert state_dict["status"] == "processado"
        assert "errors" in state_dict


class TestEndToEndWorkflow:
    """Testes end-to-end do fluxo completo."""
    
    def test_workflow_state_progression(self):
        """Testa a progressão dos estados no fluxo."""
        expected_states = [
            "iniciado",
            "carregado",
            "traduzido",
            "revisado",
            "montado",
            "salvo"
        ]
        
        state = TranslationState(file_name="workflow_test.tex")
        
        for expected_status in expected_states:
            state.status = expected_status
            assert state.status == expected_status


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
