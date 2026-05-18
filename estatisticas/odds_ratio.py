def calcular_odds_ratio(coluna_nome: str, dados: list[dict], label: str) -> dict:
    if not dados or len(dados) < 2:
        return {"coluna": label, "significativo": False, "texto": "Dados insuficientes."}

    taxas = []
    for d in dados:
        total = d['evadidos'] + d['mantidos']
        if total > 0:
            taxas.append({
                "categoria": d[coluna_nome],
                "taxa": d['evadidos'] / total,
                "evadidos": d['evadidos'],
                "mantidos": d['mantidos']
            })

    if len(taxas) < 2:
        return {"coluna": label, "significativo": False, "texto": "Sem variação suficiente."}

    taxas = sorted(taxas, key=lambda x: x['taxa'])
    menor_risco, maior_risco = taxas[0], taxas[-1]

    if menor_risco['evadidos'] == 0 or menor_risco['mantidos'] == 0 \
    or maior_risco['evadidos'] == 0 or maior_risco['mantidos'] == 0:
        return {"coluna": label, "significativo": False, "texto": "Variação extrema impede o cálculo (divisão por zero)."}

    odds_maior = maior_risco['evadidos'] / maior_risco['mantidos']
    odds_menor = menor_risco['evadidos'] / menor_risco['mantidos']
    or_value = odds_maior / odds_menor

    texto = (
        f"A categoria '{maior_risco['categoria']}' possui o maior risco. "
        f"Alunos desse grupo têm {or_value:.1f}x mais chances de evadir "
        f"do que alunos do grupo '{menor_risco['categoria']}' (menor risco)."
    )

    return {"coluna": label, "significativo": or_value > 1.5, "texto": texto}