"""Calcula estatísticas reproduzíveis do CSV tratado do projeto CAGED DF."""
from collections import Counter, defaultdict
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "caged_df_2025.csv"
COLS = ["competenciamov", "secao", "saldomovimentacao", "idade", "unidadesalariocodigo", "salario", "tipomovimentacao"]

def plus(target, series):
    for key, value in series.items():
        target[str(key)] += int(value)

def main():
    if not CSV.exists():
        raise SystemExit(f"CSV não encontrado: {CSV}")

    total = 0
    saldo_sum = 0
    salary_count = 0
    salary_sum = 0.0
    salary_excluded = 0
    missing = Counter()
    saldo_counts = Counter()
    monthly = defaultdict(Counter)
    sectors = defaultdict(Counter)
    ages = defaultdict(Counter)
    units = Counter()
    movement_types = Counter()

    for df in pd.read_csv(CSV, sep=";", decimal=",", usecols=COLS, chunksize=200_000):
        n = len(df)
        total += n
        for column in COLS:
            missing[column] += int(df[column].isna().sum())

        saldo = pd.to_numeric(df["saldomovimentacao"], errors="coerce")
        saldo_sum += int(saldo.sum())
        plus(saldo_counts, saldo.value_counts(dropna=False))

        comp = df["competenciamov"].astype("Int64").astype(str)
        for competence, part in df.groupby(comp, dropna=False):
            values = pd.to_numeric(part["saldomovimentacao"], errors="coerce")
            monthly[str(competence)]["movimentacoes"] += len(part)
            monthly[str(competence)]["admissoes_saldo_1"] += int((values == 1).sum())
            monthly[str(competence)]["desligamentos_saldo_menos_1"] += int((values == -1).sum())
            monthly[str(competence)]["saldo"] += int(values.sum())

        plus(units, df["unidadesalariocodigo"].value_counts(dropna=False))
        plus(movement_types, df["tipomovimentacao"].value_counts(dropna=False))

        df["_saldo"] = saldo
        for section, part in df.groupby("secao", dropna=False):
            sectors[str(section)]["movimentacoes"] += len(part)
            sectors[str(section)]["saldo"] += int(part["_saldo"].sum())

        age = pd.to_numeric(df["idade"], errors="coerce")
        age_band = pd.Series(8, index=df.index, dtype="int64")
        age_band.loc[age.notna() & (age < 18)] = 1
        age_band.loc[(age >= 18) & (age <= 24)] = 2
        age_band.loc[(age >= 25) & (age <= 29)] = 3
        age_band.loc[(age >= 30) & (age <= 39)] = 4
        age_band.loc[(age >= 40) & (age <= 49)] = 5
        age_band.loc[(age >= 50) & (age <= 59)] = 6
        age_band.loc[age >= 60] = 7
        for band, part in df.groupby(age_band):
            ages[str(band)]["movimentacoes"] += len(part)
            ages[str(band)]["saldo"] += int(part["_saldo"].sum())

        unit = pd.to_numeric(df["unidadesalariocodigo"], errors="coerce")
        salary = pd.to_numeric(df["salario"], errors="coerce")
        valid_salary = (unit == 5) & (salary > 0) & (salary <= 50_000)
        salary_count += int(valid_salary.sum())
        salary_sum += float(salary[valid_salary].sum())
        salary_excluded += int((~valid_salary).sum())

    unit_labels = {"1":"Hora", "2":"Dia", "3":"Semana", "4":"Quinzena", "5":"Mês", "6":"Tarefa", "7":"Variável", "99":"Não identificado"}
    age_labels = {"1":"< 18 anos", "2":"18 a 24 anos", "3":"25 a 29 anos", "4":"30 a 39 anos", "5":"40 a 49 anos", "6":"50 a 59 anos", "7":"60+ anos", "8":"Não informado"}
    result = {
        "arquivo": str(CSV.relative_to(ROOT)),
        "linhas": total,
        "competencias": dict(sorted(monthly.items())),
        "periodo": [min(monthly) if monthly else None, max(monthly) if monthly else None],
        "saldo_total": saldo_sum,
        "contagem_saldo": dict(saldo_counts),
        "unidades_salariais": {unit_labels.get(key, f"Código {key}"): value for key, value in sorted(units.items())},
        "faixas_etarias": {age_labels.get(key, key): value["movimentacoes"] for key, value in sorted(ages.items())},
        "setores": dict(sorted(sectors.items(), key=lambda item: item[1]["movimentacoes"], reverse=True)),
        "tipos_movimentacao": dict(sorted(movement_types.items())),
        "salario_mensal_valido_count": salary_count,
        "salario_mensal_valido_media": salary_sum / salary_count if salary_count else None,
        "salario_excluido_criterio_count": salary_excluded,
        "nulos_por_campo": dict(missing),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
