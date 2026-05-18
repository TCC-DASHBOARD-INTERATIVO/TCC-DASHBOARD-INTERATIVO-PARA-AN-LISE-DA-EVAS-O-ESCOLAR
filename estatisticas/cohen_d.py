import math

def calcular_cohen_d(coluna_nome: str, stats_evadidos: dict, stats_mantidos: dict, label: str) -> dict:
    """Requer as médias e desvios padrões direto do SQL para evitar sobrecarga de memória."""
    try:
        n1, m1, sd1 = stats_evadidos['qtd'], stats_evadidos['media'], stats_evadidos['desvio']
        n2, m2, sd2 = stats_mantidos['qtd'], stats_mantidos['media'], stats_mantidos['desvio']

        # Variância agrupada (Pooled Variance)
        pooled_var = (((n1 - 1) * (sd1 ** 2)) + ((n2 - 1) * (sd2 ** 2))) / (n1 + n2 - 2)
        d_cohen = abs(m1 - m2) / math.sqrt(pooled_var)

        impacto = "Grande" if d_cohen > 0.8 else "Médio" if d_cohen > 0.5 else "Pequeno"

        texto = f"A diferença nas médias de '{label}' entre quem evade e quem fica tem um impacto {impacto} (D = {d_cohen:.2f})."
        return {"coluna": label, "significativo": d_cohen > 0.2, "texto": texto}
    except Exception as e:
        return {"coluna": label, "significativo": False, "texto": f"Aguardando dados numéricos."}