"""Filtra o Novo CAGED (CAGEDMOV) para o Distrito Federal e junta os meses em um unico CSV.

Uso (na pasta do projeto):
    python filtrar_caged_df.py data/raw data/caged_df_2024_2025.csv

- Entrada: pasta com os arquivos CAGEDMOV*.txt ja extraidos (separador ';').
- Saida: um CSV so com o DF (UF = 53), tudo como texto, para o Power Query tipar depois.
"""
import sys
import unicodedata
from pathlib import Path

import pandas as pd

UF_DF = "53"  # codigo IBGE do Distrito Federal


def normaliza(nome: str) -> str:
    """minusculas e sem acento, para achar a coluna 'uf' mesmo com variacoes no cabecalho."""
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return sem_acento.strip().lower()


def main(pasta_entrada: str, arquivo_saida: str) -> None:
    arquivos = sorted(Path(pasta_entrada).glob("CAGEDMOV*.txt"))
    if not arquivos:
        sys.exit(f"Nenhum CAGEDMOV*.txt encontrado em {pasta_entrada}")

    saida = Path(arquivo_saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    if saida.exists():
        saida.unlink()

    total = 0
    for i, arq in enumerate(arquivos):
        for pedaco in pd.read_csv(arq, sep=";", dtype=str, encoding="utf-8",
                                  chunksize=500_000, keep_default_na=False):
            pedaco.columns = [normaliza(c) for c in pedaco.columns]
            df = pedaco[pedaco["uf"].str.strip() == UF_DF]
            total += len(df)
            df.to_csv(saida, mode="a", header=not saida.exists(),
                      index=False, sep=";", encoding="utf-8")
        print(f"[{i + 1}/{len(arquivos)}] {arq.name}: acumulado DF = {total:,} linhas")

    print(f"Pronto: {saida} ({total:,} linhas)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
