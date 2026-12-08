# Projeto Final de BI II — Movimentações do CAGED no Distrito Federal

Projeto acadêmico de Business Intelligence que organiza e analisa as movimentações de admissão e desligamento do Novo CAGED no Distrito Federal. A entrega contempla preparação local dos dados, exploração reproduzível em Python, modelo semântico e relatório Power BI em formato PBIP.

## Estrutura do repositório

```text
data/
  caged_df_2025.csv             # base tratada do dashboard
  raw/                          # entrada esperada CAGEDMOV*.txt; vazia neste workspace
src/
  filtrar_caged_df.py           # ETL: seleciona UF 53 e consolida arquivos mensais
  analisar_dados.py             # reproduz estatísticas usadas no relatório
  build_dashboard.py            # gera/atualiza os visuais PBIR e tema
  requirements.txt
dashboard/
  projeto_final.pbip
  projeto_final.Report/          # páginas e visuais PBIR
  projeto_final.SemanticModel/   # tabelas, medidas, relações e consultas TMDL
docs/
  RELATORIO_TECNICO.md
  ROTEIRO_APRESENTACAO.md
```

## Arquitetura e fluxo

1. Os arquivos brutos `CAGEDMOV*.txt` devem ser extraídos em `data/raw/`.
2. `src/filtrar_caged_df.py` lê os arquivos em blocos, normaliza os cabeçalhos, filtra UF `53` (Distrito Federal) e grava o CSV separado por ponto e vírgula em `data/caged_df_2025.csv`.
3. `src/analisar_dados.py` lê o CSV existente em blocos e imprime as estatísticas agregadas usadas no relatório técnico.
4. O Power Query em `dashboard/projeto_final.SemanticModel/definition/expressions.tmdl` carrega o CSV e a tabela fato aplica as transformações. O modelo relaciona a fato a calendário, faixa etária, setor, escolaridade e tipo de movimentação.
5. `src/build_dashboard.py` atualiza a página executiva e o tema do relatório PBIR. Abra `dashboard/projeto_final.pbip` no Power BI Desktop para interagir com o resultado.

## Como executar

Requisitos Python: Python 3 e pandas. Instale as dependências com:

```powershell
python -m pip install -r src/requirements.txt
```

Para recriar o CSV tratado a partir de arquivos brutos disponíveis:

```powershell
python src/filtrar_caged_df.py data/raw data/caged_df_2025.csv
```

O filtro substitui o arquivo de saída caso já exista. Para recalcular os números apresentados no relatório:

```powershell
python src/analisar_dados.py
```

Para atualizar tema e visuais do dashboard:

```powershell
python src/build_dashboard.py
```

Por fim, abra `dashboard/projeto_final.pbip` no Power BI Desktop. A consulta M atualmente aponta para `C:\Users\rilla\projeto_CAGED\data\caged_df_2025.csv`; em outra máquina, atualize esse caminho em `dashboard/projeto_final.SemanticModel/definition/expressions.tmdl` antes de atualizar o modelo.

## Dados e reprodutibilidade

O CSV tratado tem aproximadamente 96 MB e será incluído no repositório para que o dashboard tenha seu insumo. A pasta `data/raw/` está vazia; os arquivos fonte originais não estão disponíveis aqui, portanto o passo de filtragem só pode ser reexecutado quando eles forem fornecidos. As estatísticas deste projeto foram calculadas diretamente de `data/caged_df_2025.csv` (920.544 linhas; competências de janeiro a dezembro de 2025).

O relatório técnico documenta critérios e resultados. O roteiro de apresentação reserva espaços para que o grupo distribua as falas entre seus integrantes.
