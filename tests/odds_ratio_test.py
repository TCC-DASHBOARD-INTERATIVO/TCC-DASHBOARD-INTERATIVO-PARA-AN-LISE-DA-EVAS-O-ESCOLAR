# test_odds_ratio.py
import pytest
from estatisticas.odds_ratio import calcular_odds_ratio


# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def _tabela(coluna: str, grupos: dict[str, tuple[int, int]]) -> list[dict]:
    """
    Monta a lista de dicts no formato esperado pela função.

    grupos = { "categoria": (evadidos, mantidos), ... }

    Exemplo:
        _tabela("sexo", {"Masculino": (300, 700), "Feminino": (100, 900)})
    """
    return [
        {coluna: cat, "evadidos": ev, "mantidos": man}
        for cat, (ev, man) in grupos.items()
    ]


# ══════════════════════════════════════════════════════════════════════════════
# SEXO
# ══════════════════════════════════════════════════════════════════════════════

def test_sexo_or_significativo():
    """Masculino com taxa de evasão muito maior → OR > 1.5."""
    dados = _tabela("sexo", {
        "Masculino": (400, 600),
        "Feminino":  (100, 900),
    })
    resultado = calcular_odds_ratio("sexo", dados, "Sexo")
    assert resultado["significativo"] is True

def test_sexo_or_nao_significativo():
    """Taxas iguais entre sexos → OR = 1 → não significativo."""
    dados = _tabela("sexo", {
        "Masculino": (200, 800),
        "Feminino":  (200, 800),
    })
    resultado = calcular_odds_ratio("sexo", dados, "Sexo")
    assert resultado["significativo"] is False

def test_sexo_texto_menciona_categorias():
    dados = _tabela("sexo", {
        "Masculino": (400, 600),
        "Feminino":  (100, 900),
    })
    resultado = calcular_odds_ratio("sexo", dados, "Sexo")
    assert "Masculino" in resultado["texto"]
    assert "Feminino" in resultado["texto"]


# ══════════════════════════════════════════════════════════════════════════════
# COR / RAÇA
# ══════════════════════════════════════════════════════════════════════════════

def test_cor_raca_or_significativo():
    dados = _tabela("cor_raca", {
        "Preta":   (350, 150),
        "Branca":  (100, 900),
        "Parda":   (300, 700),
        "Amarela": ( 50, 950),
    })
    resultado = calcular_odds_ratio("cor_raca", dados, "Cor / Raça")
    assert resultado["significativo"] is True

def test_cor_raca_maior_risco_no_texto():
    """A categoria de maior risco deve aparecer no texto."""
    dados = _tabela("cor_raca", {
        "Preta":  (800, 200),
        "Branca": (100, 900),
    })
    resultado = calcular_odds_ratio("cor_raca", dados, "Cor / Raça")
    assert "Preta" in resultado["texto"]


# ══════════════════════════════════════════════════════════════════════════════
# FAIXA ETÁRIA
# ══════════════════════════════════════════════════════════════════════════════

def test_faixa_etaria_or_significativo():
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (500, 500),
        "18 a 24 anos":     (350, 650),
        "25 a 29 anos":     (150, 850),
        "30 anos ou mais":  ( 50, 950),
    })
    resultado = calcular_odds_ratio("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is True

def test_faixa_etaria_sem_variacao():
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (200, 800),
        "18 a 24 anos":     (200, 800),
        "25 a 29 anos":     (200, 800),
    })
    resultado = calcular_odds_ratio("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# RENDA FAMILIAR
# ══════════════════════════════════════════════════════════════════════════════

def test_renda_familiar_or_significativo():
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (700, 300),
        "0,5 a 1 SM":      (400, 600),
        "1 a 1,5 SM":      (200, 800),
        "Acima de 1,5 SM": ( 50, 950),
    })
    resultado = calcular_odds_ratio("renda_familiar", dados, "Renda Familiar")
    assert resultado["significativo"] is True

def test_renda_familiar_menor_risco_no_texto():
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (700, 300),
        "Acima de 1,5 SM": ( 50, 950),
    })
    resultado = calcular_odds_ratio("renda_familiar", dados, "Renda Familiar")
    assert "Acima de 1,5 SM" in resultado["texto"]


# ══════════════════════════════════════════════════════════════════════════════
# TURNO
# ══════════════════════════════════════════════════════════════════════════════

def test_turno_or_significativo():
    dados = _tabela("turno", {
        "Noturno":   (450, 550),
        "Matutino":  (100, 900),
        "Vespertino":(120, 880),
        "Integral":  ( 80, 920),
    })
    resultado = calcular_odds_ratio("turno", dados, "Turno")
    assert resultado["significativo"] is True

def test_turno_sem_variacao():
    dados = _tabela("turno", {
        "Matutino":  (200, 800),
        "Vespertino":(200, 800),
        "Noturno":   (200, 800),
    })
    resultado = calcular_odds_ratio("turno", dados, "Turno")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# MODALIDADE DE ENSINO
# ══════════════════════════════════════════════════════════════════════════════

def test_modalidade_or_significativo():
    dados = _tabela("modalidade_de_ensino", {
        "EAD":        (500, 500),
        "Presencial": (150, 850),
    })
    resultado = calcular_odds_ratio("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is True

def test_modalidade_sem_variacao():
    dados = _tabela("modalidade_de_ensino", {
        "EAD":        (300, 700),
        "Presencial": (300, 700),
    })
    resultado = calcular_odds_ratio("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# TIPO DE CURSO / OFERTA
# ══════════════════════════════════════════════════════════════════════════════

def test_tipo_curso_or_significativo():
    dados = _tabela("tipo_de_curso", {
        "FIC":         (500, 500),
        "Técnico":     (200, 800),
        "Tecnólogo":   (150, 850),
        "Bacharelado": (100, 900),
    })
    resultado = calcular_odds_ratio("tipo_de_curso", dados, "Tipo de Curso")
    assert resultado["significativo"] is True

def test_tipo_oferta_texto_valido():
    dados = _tabela("tipo_de_oferta", {
        "Concomitante": (200, 800),
        "Subsequente":  (400, 600),
    })
    resultado = calcular_odds_ratio("tipo_de_oferta", dados, "Tipo de Oferta")
    assert isinstance(resultado["texto"], str)
    assert len(resultado["texto"]) > 0


# ══════════════════════════════════════════════════════════════════════════════
# REGIÃO / UF
# ══════════════════════════════════════════════════════════════════════════════

def test_regiao_or_significativo():
    dados = _tabela("regiao", {
        "Norte":        (500, 500),
        "Nordeste":     (450, 550),
        "Centro-Oeste": (250, 750),
        "Sudeste":      (150, 850),
        "Sul":          (100, 900),
    })
    resultado = calcular_odds_ratio("regiao", dados, "Região")
    assert resultado["significativo"] is True

def test_uf_or_significativo():
    dados = _tabela("uf", {
        "AM": (400, 600),
        "SP": (100, 900),
        "BA": (350, 650),
        "RS": (120, 880),
    })
    resultado = calcular_odds_ratio("uf", dados, "UF")
    assert resultado["significativo"] is True

def test_regiao_sem_variacao():
    dados = _tabela("regiao", {
        "Norte":    (200, 800),
        "Nordeste": (200, 800),
        "Sudeste":  (200, 800),
        "Sul":      (200, 800),
    })
    resultado = calcular_odds_ratio("regiao", dados, "Região")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# Casos de borda
# ══════════════════════════════════════════════════════════════════════════════

def test_dados_vazios():
    resultado = calcular_odds_ratio("cat", [], "Vazio")
    assert resultado["significativo"] is False
    assert "insuficientes" in resultado["texto"].lower()

def test_dados_com_um_elemento():
    dados = [{"cat": "A", "evadidos": 10, "mantidos": 90}]
    resultado = calcular_odds_ratio("cat", dados, "Um item")
    assert resultado["significativo"] is False

def test_evadidos_zero_impede_calculo():
    """Grupo com evadidos=0 deve retornar mensagem de divisão por zero."""
    dados = _tabela("cat", {
        "A": (0,   900),
        "B": (200, 800),
    })
    resultado = calcular_odds_ratio("cat", dados, "Zero evadidos")
    assert resultado["significativo"] is False
    assert "zero" in resultado["texto"].lower()

def test_mantidos_zero_impede_calculo():
    """Grupo com mantidos=0 deve retornar mensagem de divisão por zero."""
    dados = _tabela("cat", {
        "A": (1000, 0),
        "B": (200,  800),
    })
    resultado = calcular_odds_ratio("cat", dados, "Zero mantidos")
    assert resultado["significativo"] is False
    assert "zero" in resultado["texto"].lower()

def test_total_zero_ignorado():
    """Grupo com evadidos=0 e mantidos=0 deve ser ignorado (total=0)."""
    dados = [
        {"cat": "A", "evadidos": 0,   "mantidos": 0},
        {"cat": "B", "evadidos": 200, "mantidos": 800},
        {"cat": "C", "evadidos": 100, "mantidos": 900},
    ]
    resultado = calcular_odds_ratio("cat", dados, "Total zero")
    assert "coluna" in resultado  # não explodiu


# ══════════════════════════════════════════════════════════════════════════════
# Sanidade geral: schema correto para todas as colunas
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("coluna,label", [
    ("sexo",                 "Sexo"),
    ("cor_raca",             "Cor / Raça"),
    ("faixa_etaria",         "Faixa Etária"),
    ("renda_familiar",       "Renda Familiar"),
    ("turno",                "Turno"),
    ("modalidade_de_ensino", "Modalidade de Ensino"),
    ("tipo_de_curso",        "Tipo de Curso"),
    ("regiao",               "Região"),
])
def test_schema_retorno(coluna, label):
    """Todas as colunas devem retornar dict com as chaves obrigatórias e tipos corretos."""
    dados = [
        {coluna: "Cat A", "evadidos": 100, "mantidos": 900},
        {coluna: "Cat B", "evadidos": 300, "mantidos": 700},
    ]
    resultado = calcular_odds_ratio(coluna, dados, label)
    assert {"coluna", "significativo", "texto"} <= resultado.keys()
    assert isinstance(resultado["significativo"], bool)
    assert resultado["coluna"] == label