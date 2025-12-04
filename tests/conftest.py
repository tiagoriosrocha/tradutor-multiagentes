"""
Conftest do pytest com fixtures e configurações compartilhadas.
"""

import pytest
import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import setup_logging


@pytest.fixture(scope="session", autouse=True)
def setup_test_logging():
    """Configura logging para os testes."""
    setup_logging()


@pytest.fixture
def test_data_dir(tmp_path):
    """Fornece um diretório de dados de teste temporário."""
    return tmp_path


@pytest.fixture
def sample_tex_content():
    """Fornece conteúdo LaTeX de exemplo."""
    return r"""
\documentclass{article}
\usepackage[utf-8]{inputenc}
\usepackage[portuguese]{babel}

\title{Documento de Teste}
\author{Teste}
\date{2025}

\begin{document}

\section{Introdução}

Este é um parágrafo de teste em português que será traduzido para inglês.

\section{Desenvolvimento}

Este é outro parágrafo de teste que contém mais conteúdo para ser traduzido.

\section{Conclusão}

Este é o parágrafo final de teste do documento.

\end{document}
"""
