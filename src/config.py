"""Configurações centrais do pipeline: séries, caminhos, conexão com o banco e logging."""

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Séries do SGS/BCB: código -> nome da coluna na tabela consolidada
SERIES = {
    1: "dolar",
    432: "selic",
    433: "ipca",
}

# Frequência de cada série: a API do BCB limita séries diárias a janelas de até 10 anos por consulta
SERIES_FREQUENCIA = {
    1: "diaria",
    432: "diaria",
    433: "mensal",
}

DATA_INICIAL = "01/01/2010"

URL_TEMPLATE = (
    "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
    "?formato=json&dataInicial={data_inicial}&dataFinal={data_final}"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
STAGING_DIR = PROJECT_ROOT / "data" / "staging"
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"


def ensure_dirs() -> None:
    for directory in (RAW_DIR, STAGING_DIR, OUTPUT_DIR):
        directory.mkdir(parents=True, exist_ok=True)


DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "dbname": os.getenv("POSTGRES_DB", "indicadores"),
    "user": os.getenv("POSTGRES_USER", "etl"),
    "password": os.getenv("POSTGRES_PASSWORD", "etl_password"),
}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
