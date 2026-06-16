"""Persistência da tabela consolidada em PostgreSQL (psycopg2) e Parquet."""

from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extensions import connection as Connection
from psycopg2.extras import execute_values

from src.config import DB_CONFIG, OUTPUT_DIR, get_logger

logger = get_logger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS indicadores (
    data DATE PRIMARY KEY,
    dolar NUMERIC,
    selic NUMERIC,
    ipca NUMERIC
);
"""

UPSERT_SQL = """
INSERT INTO indicadores (data, dolar, selic, ipca)
VALUES %s
ON CONFLICT (data) DO UPDATE SET
    dolar = EXCLUDED.dolar,
    selic = EXCLUDED.selic,
    ipca = EXCLUDED.ipca;
"""


def get_connection() -> Connection:
    return psycopg2.connect(**DB_CONFIG)


def create_table(conn: Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(CREATE_TABLE_SQL)
    conn.commit()


def to_postgres(df: pd.DataFrame, conn: Connection) -> None:
    df_db = df.where(pd.notnull(df), None)
    registros = [
        (row.data.date(), row.dolar, row.selic, row.ipca)
        for row in df_db.itertuples(index=False)
    ]
    with conn.cursor() as cur:
        execute_values(cur, UPSERT_SQL, registros)
    conn.commit()
    logger.info("Upsert no PostgreSQL: %d registros na tabela 'indicadores'", len(registros))


def to_parquet(df: pd.DataFrame, path: Path = None) -> Path:
    path = path or (OUTPUT_DIR / "indicadores.parquet")
    df.to_parquet(path, engine="pyarrow", index=False)
    logger.info("Parquet salvo: %s", path)
    return path
