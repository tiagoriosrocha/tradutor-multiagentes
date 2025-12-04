"""
Aplicação principal para execução do sistema multiagentes de tradução.
"""

import sys
from pathlib import Path
from datetime import datetime
from loguru import logger
from config.settings import INPUT_DIR, OUTPUT_DIR
from src.utils import setup_logging
from src.graph import TranslationGraph, TranslationState


def setup():
    """Configura o ambiente da aplicação."""
    setup_logging()
    logger.info("=" * 80)
    logger.info("SISTEMA MULTIAGENTES DE TRADUÇÃO LATEX")
    logger.info(f"Iniciado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)


def main():
    """Função principal."""
    try:
        # Configurar ambiente
        setup()
        
        # Inicializar o grafo
        logger.info("Inicializando grafo de tradução...")
        translation_graph = TranslationGraph()
        
        # Encontrar arquivos LaTeX
        logger.info(f"Procurando arquivos em: {INPUT_DIR}")
        tex_files = list(INPUT_DIR.glob("*.tex"))
        
        if not tex_files:
            logger.warning(f"Nenhum arquivo .tex encontrado em {INPUT_DIR}")
            return
        
        logger.info(f"Encontrados {len(tex_files)} arquivo(s) LaTeX")
        
        # Processar cada arquivo
        results = []
        for file_path in tex_files:
            logger.info(f"\n{'=' * 80}")
            logger.info(f"Processando: {file_path.name}")
            logger.info(f"{'=' * 80}")
            
            try:
                # Criar estado inicial
                state = TranslationState(
                    file_path=str(file_path),
                    started_at=datetime.now()
                )
                
                # Executar o grafo
                final_state = translation_graph.execute(str(file_path), state)
                
                # Registrar resultado
                results.append({
                    "file": file_path.name,
                    "status": final_state.status,
                    "output": final_state.output_file_path,
                    "errors": final_state.errors
                })
                
                # Log do resultado
                logger.info(f"\n✓ Arquivo processado com sucesso!")
                logger.info(f"  Arquivo de entrada: {file_path.name}")
                logger.info(f"  Arquivo de saída: {final_state.output_file_path}")
                logger.info(f"  Status: {final_state.status}")
                
                if final_state.review_notes:
                    logger.info(f"  Notas de revisão:")
                    for note in final_state.review_notes:
                        logger.info(f"    - {note}")
                
            except Exception as e:
                logger.error(f"✗ Erro ao processar {file_path.name}: {e}")
                results.append({
                    "file": file_path.name,
                    "status": "erro",
                    "output": None,
                    "error": str(e)
                })
        
        # Resumo final
        logger.info(f"\n{'=' * 80}")
        logger.info("RESUMO DA EXECUÇÃO")
        logger.info(f"{'=' * 80}")
        logger.info(f"Total de arquivos processados: {len(results)}")
        logger.info(f"Arquivos bem-sucedidos: {sum(1 for r in results if r['status'] != 'erro')}")
        logger.info(f"Arquivos com erro: {sum(1 for r in results if r['status'] == 'erro')}")
        
        for result in results:
            status_icon = "✓" if result["status"] != "erro" else "✗"
            logger.info(f"{status_icon} {result['file']}: {result['status']}")
        
        logger.info(f"\nArquivos de saída salvos em: {OUTPUT_DIR}")
        logger.info(f"{'=' * 80}\n")
        
        return 0
        
    except Exception as e:
        logger.critical(f"Erro crítico na aplicação: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
