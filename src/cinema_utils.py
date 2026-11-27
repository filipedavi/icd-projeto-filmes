"""Funções compartilhadas pelos notebooks do projeto.

Concentra caminhos, leitura dos dados limpos e as rotinas estatísticas
(permutação, bootstrap, correção para testes múltiplos) usadas em mais
de uma pergunta.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

# ---------------------------------------------------------------------------
# Caminhos
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATABASES = ROOT / 'databases'
RESULTADOS = ROOT / 'resultados'

RAW_CSV = DATABASES / 'TMDB_all_movies.csv'
CLEAN_PARQUET = DATABASES / 'filmes_limpo.parquet'

# Colunas da base original que o projeto usa (tabela da Entrega 1)
COLUNAS_USADAS = [
    'id', 'title', 'status', 'release_date',
    'vote_average', 'vote_count', 'imdb_id', 'imdb_rating', 'imdb_votes',
    'original_language', 'production_countries', 'genres', 'keywords',
    'budget', 'revenue', 'runtime', 'director', 'cast',
]

# Colunas que, na base original, são listas em texto. Todas usam vírgula,
# exceto keywords, que usa '|' (porque há keywords com vírgula, ex. 'helsinki, finland')
COLUNAS_LISTA = ['genres', 'production_countries', 'keywords', 'director', 'cast']
SEPARADORES = {'keywords': '|'}

SEED = 42


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
def split_lista(valor, sep=','):
    """Converte 'Drama, Comedy' em ['Drama', 'Comedy'] (NaN vira lista vazia)."""
    if not isinstance(valor, str) or not valor.strip():
        return []
    return [item.strip() for item in valor.split(sep) if item.strip()]


def carregar_limpo(colunas=None):
    """Lê a base limpa gerada por 01_Dados_e_Limpeza.ipynb."""
    if not CLEAN_PARQUET.exists():
        raise FileNotFoundError(
            f'{CLEAN_PARQUET} não encontrado. Rode antes o notebook 01_Dados_e_Limpeza.ipynb.'
        )
    df = pd.read_parquet(CLEAN_PARQUET, columns=colunas)
    # O parquet devolve listas como arrays numpy; voltamos para listas Python
    for col in COLUNAS_LISTA:
        if col in df.columns:
            df[col] = df[col].map(lambda v: list(v) if v is not None else [])
    return df


def salvar_figura(fig, nome):
    """Salva a figura em resultados/<nome>.png."""
    RESULTADOS.mkdir(exist_ok=True)
    fig.savefig(RESULTADOS / f'{nome}.png', dpi=120, bbox_inches='tight')


def salvar_tabela(df, nome):
    """Salva uma tabela de resultado em resultados/<nome>.csv."""
    RESULTADOS.mkdir(exist_ok=True)
    df.to_csv(RESULTADOS / f'{nome}.csv', index=True)


def matriz_pertinencia(listas, grupos):
    """Matriz esparsa (n_filmes x n_grupos) com 1 quando o filme pertence ao grupo.

    `listas` é uma Series em que cada elemento é a lista de rótulos do filme
    (ex.: os gêneros). Funciona também para rótulos únicos, passados como
    listas de um elemento.
    """
    indice = {g: j for j, g in enumerate(grupos)}
    linhas, colunas = [], []
    for i, rotulos in enumerate(listas):
        for r in set(rotulos):
            j = indice.get(r)
            if j is not None:
                linhas.append(i)
                colunas.append(j)
    dados = np.ones(len(linhas), dtype=np.float64)
    return sparse.csr_matrix((dados, (linhas, colunas)), shape=(len(listas), len(grupos)))


# ---------------------------------------------------------------------------
# Estatística
# ---------------------------------------------------------------------------
def teste_permutacao_grupos(valores, M, n_perm=1000, lote=100, seed=SEED):
    """Teste de permutação 'grupo contra o resto' para vários grupos de uma vez.

    Para cada coluna g de M, a estatística é
        média(valores | pertence a g) - média(valores | não pertence a g).
    Sob H0 (o rótulo não importa), embaralhar os valores entre os filmes não
    altera a distribuição da estatística. Os filmes podem pertencer a vários
    grupos (gêneros, países), pois a estrutura de pertinência é preservada.

    Retorna DataFrame com n, diferença observada e p-valor bilateral.
    """
    rng = np.random.default_rng(seed)
    valores = np.asarray(valores, dtype=np.float64)
    N = len(valores)
    total = valores.sum()
    n_g = np.asarray(M.sum(axis=0)).ravel()
    MT = M.T.tocsr()

    def diferenca(somas):
        # somas: (n_grupos,) ou (n_grupos, k)
        ng = n_g.reshape(-1, 1) if somas.ndim == 2 else n_g
        return somas / ng - (total - somas) / (N - ng)

    obs = diferenca(MT @ valores)
    extremos = np.zeros_like(obs)
    feitas = 0
    while feitas < n_perm:
        k = min(lote, n_perm - feitas)
        perm = np.column_stack([rng.permutation(valores) for _ in range(k)])
        dif_perm = diferenca(MT @ perm)
        extremos += (np.abs(dif_perm) >= np.abs(obs).reshape(-1, 1)).sum(axis=1)
        feitas += k

    p = (extremos + 1) / (n_perm + 1)
    return pd.DataFrame({'n': n_g.astype(int), 'diferenca': obs, 'p_valor': p})


def teste_permutacao_duas_amostras(a, b, estatistica=np.mean, n_perm=5000, seed=SEED):
    """Teste de permutação bilateral para estatistica(a) - estatistica(b)."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    juntos = np.concatenate([a, b])
    na = len(a)
    obs = estatistica(a) - estatistica(b)
    dist = np.empty(n_perm)
    for i in range(n_perm):
        rng.shuffle(juntos)
        dist[i] = estatistica(juntos[:na]) - estatistica(juntos[na:])
    p = (np.sum(np.abs(dist) >= abs(obs)) + 1) / (n_perm + 1)
    return obs, p, dist


def bootstrap_ic(valores, estatistica=np.mean, n_boot=2000, alpha=0.05, seed=SEED):
    """Intervalo de confiança percentil por bootstrap."""
    rng = np.random.default_rng(seed)
    valores = np.asarray(valores, dtype=float)
    n = len(valores)
    if n == 0:
        return np.nan, np.nan
    amostras = np.empty(n_boot)
    for i in range(n_boot):
        amostras[i] = estatistica(valores[rng.integers(0, n, n)])
    return tuple(np.quantile(amostras, [alpha / 2, 1 - alpha / 2]))


def bootstrap_ic_diferenca(a, b, estatistica=np.mean, n_boot=2000, alpha=0.05, seed=SEED):
    """IC por bootstrap para estatistica(a) - estatistica(b), reamostrando cada grupo."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    dif = np.empty(n_boot)
    for i in range(n_boot):
        dif[i] = (estatistica(a[rng.integers(0, len(a), len(a))])
                  - estatistica(b[rng.integers(0, len(b), len(b))]))
    return tuple(np.quantile(dif, [alpha / 2, 1 - alpha / 2])), dif


def benjamini_hochberg(p_valores):
    """p-valores ajustados por Benjamini-Hochberg (controle da taxa de falsas descobertas)."""
    p = np.asarray(p_valores, dtype=float)
    m = len(p)
    ordem = np.argsort(p)
    ajustado = p[ordem] * m / np.arange(1, m + 1)
    ajustado = np.minimum.accumulate(ajustado[::-1])[::-1]
    saida = np.empty(m)
    saida[ordem] = np.clip(ajustado, 0, 1)
    return saida
