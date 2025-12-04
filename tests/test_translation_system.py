"""
Testes unitários para o sistema de tradução.
"""

import pytest
from pathlib import Path
from src.utils import TexParser, load_tex_file, save_tex_file
from src.agents import LoaderAgent, TranslatorAgent, ReviewerAgent, AssemblerAgent
from src.graph import TranslationState, TranslationGraph
from config.settings import INPUT_DIR, OUTPUT_DIR


class TestTexParser:
    """Testes para o parser LaTeX."""
    
    @pytest.fixture
    def sample_tex_file(self, tmp_path):
        """Cria um arquivo LaTeX de exemplo."""
        content = r"""
\documentclass{article}
\begin{document}
Este é um parágrafo em português.

Este é outro parágrafo em português.
\end{document}
"""
        file_path = tmp_path / "test.tex"
        file_path.write_text(content)
        return file_path
    
    def test_load_tex_file(self, sample_tex_file):
        """Testa carregamento de arquivo LaTeX."""
        content = load_tex_file(sample_tex_file)
        assert "\\documentclass" in content
        assert "\\begin{document}" in content
    
    def test_tex_parser_initialization(self, sample_tex_file):
        """Testa inicialização do parser."""
        parser = TexParser(sample_tex_file)
        assert parser.content is not None
        assert "\\documentclass" in parser.content
    
    def test_extract_preamble(self, sample_tex_file):
        """Testa extração do preâmbulo."""
        parser = TexParser(sample_tex_file)
        preamble = parser.extract_preamble()
        assert "\\documentclass" in preamble
    
    def test_extract_body(self, sample_tex_file):
        """Testa extração do corpo do documento."""
        parser = TexParser(sample_tex_file)
        body = parser.extract_body()
        assert "Este é um parágrafo" in body
        assert "\\documentclass" not in body
    
    def test_split_into_paragraphs(self, sample_tex_file):
        """Testa divisão em parágrafos."""
        parser = TexParser(sample_tex_file)
        paragraphs = parser.split_into_paragraphs()
        assert len(paragraphs) >= 2
        assert "parágrafo" in paragraphs[0]
    
    def test_preserve_latex_commands(self, sample_tex_file):
        """Testa preservação de comandos LaTeX."""
        parser = TexParser(sample_tex_file)
        text = r"O \textbf{texto} com \emph{comandos}."
        clean_text, commands = parser.preserve_latex_commands(text)
        assert len(commands) > 0
        assert "__LATEX_COMMAND_" in clean_text
    
    def test_restore_latex_commands(self, sample_tex_file):
        """Testa restauração de comandos LaTeX."""
        parser = TexParser(sample_tex_file)
        original_text = r"O \textbf{texto} com \emph{comandos}."
        clean_text, commands = parser.preserve_latex_commands(original_text)
        restored_text = parser.restore_latex_commands(clean_text, commands)
        # Os comandos devem estar restaurados
        assert "\\textbf" in restored_text or "\\emph" in restored_text


class TestLoaderAgent:
    """Testes para o agente carregador."""
    
    def test_loader_initialization(self):
        """Testa inicialização do agente carregador."""
        loader = LoaderAgent()
        assert loader.model is not None
        assert loader.ollama_client is not None
    
    def test_get_tex_files(self, tmp_path):
        """Testa busca de arquivos LaTeX."""
        # Criar arquivos de teste
        (tmp_path / "test1.tex").write_text("\\documentclass{article}")
        (tmp_path / "test2.tex").write_text("\\documentclass{article}")
        (tmp_path / "test.txt").write_text("não tex")
        
        loader = LoaderAgent()
        files = loader.get_tex_files(tmp_path)
        assert len(files) == 2
        assert all(f.suffix == ".tex" for f in files)


class TestTranslationState:
    """Testes para o estado de tradução."""
    
    def test_state_initialization(self):
        """Testa inicialização do estado."""
        state = TranslationState(file_name="test.tex")
        assert state.file_name == "test.tex"
        assert state.status == "iniciado"
        assert state.errors == []
    
    def test_add_error(self):
        """Testa adição de erro ao estado."""
        state = TranslationState()
        state.add_error("Erro de teste")
        assert len(state.errors) == 1
        assert "Erro de teste" in state.errors[0]
    
    def test_add_review_note(self):
        """Testa adição de nota de revisão."""
        state = TranslationState()
        state.add_review_note("Nota de teste")
        assert len(state.review_notes) == 1
        assert "Nota de teste" in state.review_notes[0]
    
    def test_to_dict(self):
        """Testa conversão do estado para dicionário."""
        state = TranslationState(file_name="test.tex")
        state_dict = state.to_dict()
        assert state_dict["file_name"] == "test.tex"
        assert "status" in state_dict


class TestTranslationGraph:
    """Testes para o grafo de tradução."""
    
    def test_graph_initialization(self):
        """Testa inicialização do grafo."""
        graph = TranslationGraph()
        assert graph.graph is not None
        assert graph.loader is not None
        assert graph.translator is not None
        assert graph.reviewer is not None
        assert graph.assembler is not None
    
    def test_graph_structure(self):
        """Testa estrutura do grafo."""
        graph = TranslationGraph()
        # O grafo deve estar compilado
        assert graph.graph is not None


class TestSaveTexFile:
    """Testes para salvamento de arquivos LaTeX."""
    
    def test_save_tex_file(self, tmp_path):
        """Testa salvamento de arquivo LaTeX."""
        content = "\\documentclass{article}\n\\begin{document}\nTeste\n\\end{document}"
        output_path = tmp_path / "output.tex"
        
        save_tex_file(output_path, content)
        
        assert output_path.exists()
        assert output_path.read_text() == content
    
    def test_save_creates_directory(self, tmp_path):
        """Testa se salvamento cria diretório automaticamente."""
        content = "\\documentclass{article}"
        nested_path = tmp_path / "subdir" / "nested" / "file.tex"
        
        save_tex_file(nested_path, content)
        
        assert nested_path.exists()
        assert nested_path.read_text() == content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
