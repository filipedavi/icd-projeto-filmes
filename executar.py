"""Executa a entrega final a partir da raiz do projeto e exporta o HTML.

Uso (na raiz do projeto, com o ambiente do requirements.txt ativado):

    python executar.py                 # executa entregas/entrega_final.ipynb e gera relatorio/entrega_final.html
    python executar.py --so-html       # só exporta o HTML do notebook já executado
    python executar.py --notebook entregas/entrega2_corrigida.ipynb

Pré-requisito: databases/TMDB_all_movies.csv (veja databases/README.md).
"""
import argparse
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--notebook', default='entregas/entrega_final.ipynb')
    parser.add_argument('--so-html', action='store_true', help='não executa, só exporta o HTML')
    args = parser.parse_args()

    notebook = RAIZ / args.notebook
    if not notebook.exists():
        sys.exit(f'notebook não encontrado: {notebook}')
    base = RAIZ / 'databases' / 'TMDB_all_movies.csv'
    if not args.so_html and not base.exists():
        sys.exit(f'base não encontrada: {base}\nveja databases/README.md')

    if not args.so_html:
        print(f'executando {notebook.relative_to(RAIZ)} ...')
        subprocess.run([sys.executable, '-m', 'jupyter', 'nbconvert', '--to', 'notebook', '--execute', '--inplace',
                        '--ExecutePreprocessor.timeout=3600', notebook.name], cwd=notebook.parent, check=True)

    saida = RAIZ / 'relatorio'
    saida.mkdir(exist_ok=True)
    print(f'exportando para {saida.relative_to(RAIZ)}/{notebook.stem}.html ...')
    subprocess.run([sys.executable, '-m', 'jupyter', 'nbconvert', '--to', 'html', str(notebook),
                    '--output-dir', str(saida)], cwd=RAIZ, check=True)
    print('pronto')


if __name__ == '__main__':
    main()
