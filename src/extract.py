"""Extração das séries do SGS/BCB e persistência da camada raw (JSON imutável)."""

import json
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import requests

from src.config import RAW_DIR, SERIES_FREQUENCIA, URL_TEMPLATE, get_logger

logger = get_logger(__name__)

# A API do BCB retorna 406 para o User-Agent padrão do requests; um header de navegador resolve.
HEADERS = {"User-Agent": "Mozilla/5.0"}

# A API limita séries diárias a uma janela de consulta de, no máximo, 10 anos.
JANELA_MAX_DIAS = 365 * 9

MAX_TENTATIVAS = 3


def _date_windows(data_inicial: str, data_final: date) -> list[tuple[str, str]]:
    inicio = datetime.strptime(data_inicial, "%d/%m/%Y").date()
    janelas = []
    while inicio <= data_final:
        fim = min(inicio + timedelta(days=JANELA_MAX_DIAS), data_final)
        janelas.append((inicio.strftime("%d/%m/%Y"), fim.strftime("%d/%m/%Y")))
        inicio = fim + timedelta(days=1)
    return janelas


def _request_window(codigo: int, data_inicial: str, data_final: str) -> list[dict]:
    url = URL_TEMPLATE.format(codigo=codigo, data_inicial=data_inicial, data_final=data_final)
    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=60)
            if resp.status_code >= 500 and tentativa < MAX_TENTATIVAS:
                logger.warning("Erro %s na API (tentativa %d/%d), retentando...", resp.status_code, tentativa, MAX_TENTATIVAS)
                time.sleep(2 * tentativa)
                continue
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestException as exc:
            if tentativa < MAX_TENTATIVAS:
                logger.warning("Erro de rede (%s) na API (tentativa %d/%d), retentando...", exc, tentativa, MAX_TENTATIVAS)
                time.sleep(2 * tentativa)
                continue
            raise


def extract_serie(codigo: int, data_inicial: str, frequencia: str) -> list[dict]:
    hoje = date.today()
    logger.info("Extraindo série %s (%s) a partir de %s", codigo, frequencia, data_inicial)

    if frequencia == "diaria":
        dados = []
        for inicio, fim in _date_windows(data_inicial, hoje):
            logger.info("  janela %s a %s", inicio, fim)
            dados.extend(_request_window(codigo, inicio, fim))
        return dados

    return _request_window(codigo, data_inicial, hoje.strftime("%d/%m/%Y"))


def save_raw(codigo: int, dados: list[dict]) -> Path:
    path = RAW_DIR / f"serie_{codigo}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    logger.info("Camada raw salva: %s (%d registros)", path, len(dados))
    return path


def run_extract(series: dict[int, str], data_inicial: str) -> dict[int, list[dict]]:
    resultados = {}
    for codigo in series:
        frequencia = SERIES_FREQUENCIA[codigo]
        dados = extract_serie(codigo, data_inicial, frequencia)
        save_raw(codigo, dados)
        resultados[codigo] = dados
    return resultados
