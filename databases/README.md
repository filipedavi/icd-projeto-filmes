# Bases de dados

Os arquivos de dados não vão para o repositório (cerca de 800 MB). Para rodar o projeto:

1. Baixe o **TMDB Movies Dataset: Daily Updates** no Kaggle:
   https://www.kaggle.com/datasets/alanvourch/tmdb-movies-daily-updates
2. Use a versão de **12/09/2026**, a mesma da Entrega 1. Como a base é atualizada todo dia,
   baixar a versão atual muda os números. No Kaggle, escolha a versão na aba *Data* → *Version*;
   pela contagem diária, deve ser a **versão ≈ 999** (a 1023 é de 06/10/2026). Confira a data antes de baixar.
   Pela linha de comando, sem login, com o `kagglehub` (está no requirements.txt):

   ```bash
   python -c "import kagglehub, shutil; p = kagglehub.dataset_download('alanvourch/tmdb-movies-daily-updates/versions/999'); shutil.copy(p + '/TMDB_all_movies.csv', 'databases/')"
   ```

3. Deixe o arquivo como `databases/TMDB_all_movies.csv`.

As entregas leem o CSV direto (`entregas/*.ipynb` usam `../databases/TMDB_all_movies.csv`; no Colab, baixam pelo `kagglehub`).
