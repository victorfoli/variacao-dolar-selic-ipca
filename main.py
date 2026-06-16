"""Orquestração do pipeline ETL: Extract -> Transform -> Load -> Visualize."""

from src.config import DATA_INICIAL, OUTPUT_DIR, SERIES, ensure_dirs, get_logger
from src.extract import run_extract
from src.load import create_table, get_connection, to_parquet, to_postgres
from src.transform import run_transform
from src.visualize import plot_indicadores

logger = get_logger(__name__)


def main() -> None:
    ensure_dirs()

    logger.info("=== EXTRACT ===")
    raw_por_codigo = run_extract(SERIES, DATA_INICIAL)

    logger.info("=== TRANSFORM ===")
    df_consolidado = run_transform(raw_por_codigo, SERIES)

    logger.info("=== LOAD ===")
    conn = get_connection()
    try:
        create_table(conn)
        to_postgres(df_consolidado, conn)
    finally:
        conn.close()
    parquet_path = to_parquet(df_consolidado)

    logger.info("=== VISUALIZE ===")
    png_path = plot_indicadores(df_consolidado)

    logger.info("Pipeline concluído com sucesso.")
    logger.info("Artefatos gerados em: %s", OUTPUT_DIR)
    logger.info("  - Tabela 'indicadores' no PostgreSQL")
    logger.info("  - Parquet: %s", parquet_path)
    logger.info("  - Gráfico: %s", png_path)


if __name__ == "__main__":
    main()
