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

    taxa_maior = maior_risco['taxa'] * 100
    taxa_menor = menor_risco['taxa'] * 100

    if or_value >= 3:
        intensidade = "muito mais chances"
    elif or_value >= 2:
        intensidade = "o dobro de chances"
    else:
        intensidade = "mais chances"

    texto = (
        f"Alunos do grupo '{maior_risco['categoria']}' têm {or_value:.1f}x {intensidade} de evadir "
        f"do que alunos de '{menor_risco['categoria']}' "
        f"({taxa_maior:.1f}% vs {taxa_menor:.1f}% de taxa de evasão)."
    )

    return {"coluna": label, "significativo": or_value > 1.5, "texto": texto}