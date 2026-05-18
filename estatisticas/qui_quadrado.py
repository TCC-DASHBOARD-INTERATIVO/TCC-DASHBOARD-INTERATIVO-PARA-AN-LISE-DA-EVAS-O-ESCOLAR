import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency


def calcular_qui_quadrado(coluna_nome: str, dados: list[dict], label: str) -> dict:
    if not dados or len(dados) < 2:
        return {"coluna": label, "significativo": False, "texto": "Dados insuficientes."}

    df = pd.DataFrame(dados).set_index(coluna_nome).fillna(0)
    n_total = df.values.sum()

    if n_total == 0:
        return {"coluna": label, "significativo": False, "texto": "Sem dados."}

    try:
        chi2, p_value, _, _ = chi2_contingency(df)
        n_rows, n_cols = df.shape
        k = min(n_rows, n_cols) - 1
        v_cramer = float(np.sqrt(chi2 / (n_total * k))) if k > 0 else 0.0
    except Exception as e:
        return {"coluna": label, "significativo": False, "texto": f"Erro: {e}"}

    forca = "Forte" if v_cramer >= 0.3 else "Moderada" if v_cramer >= 0.1 else "Fraca"

    return {
        "coluna": label,
        "significativo": bool(p_value < 0.05),
        "texto": f"Força: {forca} (V de Cramer: {v_cramer:.2f}). O p-value foi {p_value:.2e}."
    }