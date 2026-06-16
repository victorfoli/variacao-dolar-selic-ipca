"""Limpeza, casting, agregação mensal e consolidação das séries."""

import json
from functools import reduce

import pandas as pd

from src.config import RAW_DIR, STAGING_DIR, get_logger

logger = get_logger(__name__)


def load_raw(codigo: int) -> list[dict]:
    path = RAW_DIR / f"serie_{codigo}.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def serie_to_df(dados: list[dict], nome: str) -> pd.DataFrame:
    df = pd.DataFrame(dados)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df[nome] = pd.to_numeric(df["valor"], errors="coerce")
    return df[["data", nome]]


def to_monthly(df: pd.DataFrame, nome: str, agg: str = "mean") -> pd.DataFrame:
    mensal = df.set_index("data")[nome].resample("MS").agg(agg)
    return mensal.reset_index()


def consolidar(series_dfs: list[pd.DataFrame]) -> pd.DataFrame:
    consolidado = reduce(
        lambda left, right: pd.merge(left, right, on="data", how="outer"),
        series_dfs,
    )
    consolidado = consolidado.sort_values("data").reset_index(drop=True)
    logger.info(
        "Consolidação: %d linhas, período %s a %s",
        len(consolidado),
        consolidado["data"].min().date(),
        consolidado["data"].max().date(),
    )
    return consolidado


def run_transform(raw_por_codigo: dict[int, list[dict]], series: dict[int, str]) -> pd.DataFrame:
    series_mensais = []
    for codigo, nome in series.items():
        df = serie_to_df(raw_por_codigo[codigo], nome)
        df_mensal = to_monthly(df, nome)
        df_mensal.to_parquet(STAGING_DIR / f"{nome}_clean.parquet", engine="pyarrow", index=False)
        logger.info("Série '%s' agregada mensalmente: %d registros", nome, len(df_mensal))
        series_mensais.append(df_mensal)
    return consolidar(series_mensais)
