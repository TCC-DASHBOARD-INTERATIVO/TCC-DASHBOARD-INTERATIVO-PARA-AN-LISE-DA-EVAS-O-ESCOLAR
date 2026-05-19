import numpy as np
from scipy.stats import norm


def calcular_teste_z(coluna_nome: str, dados: list[dict], label: str) -> dict:
    """
    Teste Z para comparação de duas proporções independentes.

    Compara a taxa de evasão do grupo de MAIOR risco contra o de MENOR risco.

    Parâmetros
    ----------
    coluna_nome : str
        Nome da chave que identifica a categoria em cada dict.
    dados : list[dict]
        Lista de dicts com as chaves: coluna_nome, 'evadidos', 'mantidos'.
        Exemplo:
            [
                {"turno": "Noturno",  "evadidos": 450, "mantidos": 550},
                {"turno": "Matutino", "evadidos": 100, "mantidos": 900},
            ]
    label : str
        Rótulo descritivo retornado no resultado.

    Retorna
    -------
    dict com as chaves:
        - coluna        (str)
        - significativo (bool) : True se p-value < 0.05
        - z_stat        (float): estatística Z
        - p_value       (float): p-value bicaudal
        - p1            (float): proporção do grupo de maior risco
        - p2            (float): proporção do grupo de menor risco
        - grupo_maior   (str)  : categoria de maior taxa de evasão
        - grupo_menor   (str)  : categoria de menor taxa de evasão
        - texto         (str)  : resumo legível
    """

    # ── 1. Validação ──────────────────────────────────────────────────────────
    if not dados or len(dados) < 2:
        return _erro(label, "Dados insuficientes (mínimo 2 grupos).")

    grupos = []
    for d in dados:
        ev = d.get("evadidos", 0)
        man = d.get("mantidos", 0)
        n = ev + man
        if n > 0:
            grupos.append({
                "categoria": d[coluna_nome],
                "evadidos": ev,
                "mantidos": man,
                "n": n,
                "proporcao": ev / n,
            })

    if len(grupos) < 2:
        return _erro(label, "Sem variação suficiente entre os grupos.")

    # ── 2. Identifica maior e menor risco ─────────────────────────────────────
    grupos = sorted(grupos, key=lambda x: x["proporcao"])
    menor, maior = grupos[0], grupos[-1]

    p1, n1 = maior["proporcao"], maior["n"]
    p2, n2 = menor["proporcao"], menor["n"]

    # ── 3. Proporção combinada (pooled) ───────────────────────────────────────
    p_pool = (maior["evadidos"] + menor["evadidos"]) / (n1 + n2)

    # ── 4. Erro padrão ────────────────────────────────────────────────────────
    erro_padrao = np.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))

    if erro_padrao == 0:
        return _erro(label, "Erro padrão zero — proporções idênticas, sem variação.")

    # ── 5. Estatística Z e p-value (bicaudal) ─────────────────────────────────
    z_stat = (p1 - p2) / erro_padrao
    p_value = float(2 * (1 - norm.cdf(abs(z_stat))))

    # ── 6. Resultado ──────────────────────────────────────────────────────────
    significativo = p_value < 0.05
    conclusao = "é estatisticamente significativa" if significativo else "não é estatisticamente significativa"

    texto = (
        f"O grupo '{maior['categoria']}' tem taxa de evasão de {p1:.1%}, "
        f"enquanto '{menor['categoria']}' tem apenas {p2:.1%}. "
        f"Essa diferença de {p1 - p2:.1%} entre os grupos extremos "
        f"{'é real e não ocorre por acaso' if significativo else 'não é estatisticamente relevante'} "
        f"(Z = {z_stat:.1f}, p = {p_value:.2e})."
    )
    return {
        "coluna":       label,
        "significativo": bool(significativo),
        "z_stat":       round(z_stat, 6),
        "p_value":      round(p_value, 6),
        "p1":           round(p1, 6),
        "p2":           round(p2, 6),
        "grupo_maior":  maior["categoria"],
        "grupo_menor":  menor["categoria"],
        "texto":        texto,
    }


# ── Helper ────────────────────────────────────────────────────────────────────

def _erro(label: str, mensagem: str) -> dict:
    return {
        "coluna":        label,
        "significativo": False,
        "z_stat":        None,
        "p_value":       None,
        "p1":            None,
        "p2":            None,
        "grupo_maior":   None,
        "grupo_menor":   None,
        "texto":         mensagem,
    }