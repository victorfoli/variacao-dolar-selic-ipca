"""Geração do gráfico de evolução temporal dos indicadores."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.config import OUTPUT_DIR, get_logger

logger = get_logger(__name__)

PAINEIS = [
    ("dolar", "Dólar (compra) - R$"),
    ("selic", "Taxa Selic (meta) - % a.a."),
    ("ipca", "IPCA (variação mensal) - %"),
]


def plot_indicadores(df: pd.DataFrame, path: Path = None) -> Path:
    path = path or (OUTPUT_DIR / "evolucao_indicadores.png")

    fig, axes = plt.subplots(len(PAINEIS), 1, figsize=(10, 8), sharex=True)
    fig.suptitle("Evolução dos Indicadores Econômicos (BCB)", fontsize=14)

    for ax, (coluna, titulo) in zip(axes, PAINEIS):
        ax.plot(df["data"], df[coluna])
        ax.set_title(titulo, fontsize=10)
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("Data")
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)

    logger.info("Gráfico salvo: %s", path)
    return path
