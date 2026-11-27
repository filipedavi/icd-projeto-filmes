# Recepção do público e desempenho financeiro no cinema

Projeto da disciplina Introdução à Ciência de Dados (DCC/UFMG), 2026/2.
Por Filipe Davi Gomes, Leonardo Borges de Oliveira, Mariana Moreira Brito e Marina Lopes da Cruz Araújo.

Analisamos dados do TMDb e do IMDb em quatro perguntas: a divergência de avaliação entre as duas plataformas, a sazonalidade da receita, a evolução das temáticas ao longo das décadas e a influência de diretores e elencos sobre nota e bilheteria.

## Perguntas

| | Pergunta | Métodos | Responsável |
|---|---|---|---|
| P1 | Os públicos do IMDb e do TMDb avaliam os filmes de forma sistematicamente diferente conforme gênero, idioma, país e época? | Notas padronizadas por plataforma, testes de permutação, IC por bootstrap, Bonferroni | Filipe |
| P2 | Existe algum período do ano em que filmes tendem a gerar mais receita? | Log da receita ajustado pela década, permutação por mês, teste global por η², bootstrap, Bonferroni | Marina |
| P3 | Como as temáticas dos filmes evoluíram em relação ao período em que foram produzidas? | Frequência relativa e *lift* de palavras-chave por década, temáticas, permutação, Bonferroni | Mariana |
| P4 | Existe correlação forte entre elenco/diretor e a avaliação e receita dos filmes? | Histórico prévio sem vazamento, correlação, efeito por profissional, regressão linear com validação temporal | Leonardo |

## Dados

[TMDB Movies Dataset: Daily Updates](https://www.kaggle.com/datasets/alanvourch/tmdb-movies-daily-updates), de Alan Vourc'h: base do TMDb com as notas do IMDb. Versão de 12/09/2026, com 1.243.352 filmes e 30 colunas. O CSV não está no repositório; veja [`databases/README.md`](databases/README.md).

## Estrutura

```
entregas/entrega_final.ipynb      entrega final (notebook completo, com saídas)
entregas/entrega2.ipynb           entrega 2, como foi enviada em 16/10
docs/icd_entrega1_proposta.pdf    proposta (entrega 1)
notebooks/                        rascunhos por etapa: limpeza, AED, P1 a P4 e regressões
src/cinema_utils.py               rotinas compartilhadas dos rascunhos
templates/                        modelos do Moodle
databases/                        TMDB_all_movies.csv (não versionado)
executar.py                       executa a entrega final e exporta o HTML em relatorio/
```

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python executar.py              # precisa de databases/TMDB_all_movies.csv
```

No Colab, a célula de configuração baixa a base pelo `kagglehub`; localmente ela lê o CSV em `databases/`. A leitura usa cerca de 3 a 4 GB de RAM. `python executar.py --so-html` só exporta o HTML do notebook já executado.
