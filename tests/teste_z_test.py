# test_teste_z.py
import pytest
from estatisticas.teste_z import calcular_teste_z


# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def _tabela(coluna: str, grupos: dict[str, tuple[int, int]]) -> list[dict]:
    """
    grupos = { "categoria": (evadidos, mantidos), ... }
    """
    return [
        {coluna: cat, "evadidos": ev, "mantidos": man}
        for cat, (ev, man) in grupos.items()
    ]


# ══════════════════════════════════════════════════════════════════════════════
# SEXO
# ══════════════════════════════════════════════════════════════════════════════

def test_sexo_z_significativo():
    """Diferença grande de proporção → Z alto → significativo."""
    dados = _tabela("sexo", {
        "Masculino": (4000, 6000),
        "Feminino":  (1000, 9000),
    })
    resultado = calcular_teste_z("sexo", dados, "Sexo")
    assert resultado["significativo"] is True

def test_sexo_z_nao_significativo():
    """Proporções iguais → Z ≈ 0 → não significativo."""
    dados = _tabela("sexo", {
        "Masculino": (2000, 8000),
        "Feminino":  (2000, 8000),
    })
    resultado = calcular_teste_z("sexo", dados, "Sexo")
    assert resultado["significativo"] is False

def test_sexo_grupo_maior_no_texto():
    dados = _tabela("sexo", {
        "Masculino": (4000, 6000),
        "Feminino":  (1000, 9000),
    })
    resultado = calcular_teste_z("sexo", dados, "Sexo")
    assert resultado["grupo_maior"] == "Masculino"
    assert resultado["grupo_menor"] == "Feminino"
    assert "Masculino" in resultado["texto"]
    assert "Feminino" in resultado["texto"]


# ══════════════════════════════════════════════════════════════════════════════
# COR / RAÇA
# ══════════════════════════════════════════════════════════════════════════════

def test_cor_raca_z_significativo():
    dados = _tabela("cor_raca", {
        "Preta":   (3500, 1500),
        "Branca":  (1000, 9000),
        "Parda":   (3000, 7000),
        "Amarela": ( 500, 9500),
    })
    resultado = calcular_teste_z("cor_raca", dados, "Cor / Raça")
    assert resultado["significativo"] is True

def test_cor_raca_p_value_presente():
    dados = _tabela("cor_raca", {
        "Preta":  (3500, 1500),
        "Branca": (1000, 9000),
    })
    resultado = calcular_teste_z("cor_raca", dados, "Cor / Raça")
    assert resultado["p_value"] is not None
    assert 0 <= resultado["p_value"] <= 1


# ══════════════════════════════════════════════════════════════════════════════
# FAIXA ETÁRIA
# ══════════════════════════════════════════════════════════════════════════════

def test_faixa_etaria_z_significativo():
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (5000, 5000),
        "18 a 24 anos":     (3500, 6500),
        "25 a 29 anos":     (1500, 8500),
        "30 anos ou mais":  ( 500, 9500),
    })
    resultado = calcular_teste_z("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is True

def test_faixa_etaria_z_nao_significativo():
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (2000, 8000),
        "18 a 24 anos":     (2000, 8000),
        "25 a 29 anos":     (2000, 8000),
    })
    resultado = calcular_teste_z("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# RENDA FAMILIAR
# ══════════════════════════════════════════════════════════════════════════════

def test_renda_familiar_z_significativo():
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (7000, 3000),
        "0,5 a 1 SM":      (4000, 6000),
        "1 a 1,5 SM":      (2000, 8000),
        "Acima de 1,5 SM": ( 500, 9500),
    })
    resultado = calcular_teste_z("renda_familiar", dados, "Renda Familiar")
    assert resultado["significativo"] is True

def test_renda_familiar_proporcoes_corretas():
    """p1 deve ser maior que p2."""
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (7000, 3000),
        "Acima de 1,5 SM": ( 500, 9500),
    })
    resultado = calcular_teste_z("renda_familiar", dados, "Renda Familiar")
    assert resultado["p1"] > resultado["p2"]


# ══════════════════════════════════════════════════════════════════════════════
# TURNO
# ══════════════════════════════════════════════════════════════════════════════

def test_turno_z_significativo():
    dados = _tabela("turno", {
        "Noturno":   (4500, 5500),
        "Matutino":  (1000, 9000),
        "Vespertino":(1200, 8800),
        "Integral":  ( 800, 9200),
    })
    resultado = calcular_teste_z("turno", dados, "Turno")
    assert resultado["significativo"] is True

def test_turno_z_nao_significativo():
    dados = _tabela("turno", {
        "Matutino":  (2000, 8000),
        "Vespertino":(2000, 8000),
        "Noturno":   (2000, 8000),
    })
    resultado = calcular_teste_z("turno", dados, "Turno")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# MODALIDADE DE ENSINO
# ══════════════════════════════════════════════════════════════════════════════

def test_modalidade_z_significativo():
    dados = _tabela("modalidade_de_ensino", {
        "EAD":        (5000, 5000),
        "Presencial": (1500, 8500),
    })
    resultado = calcular_teste_z("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is True

def test_modalidade_z_nao_significativo():
    dados = _tabela("modalidade_de_ensino", {
        "EAD":        (3000, 7000),
        "Presencial": (3000, 7000),
    })
    resultado = calcular_teste_z("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# TIPO DE CURSO / OFERTA
# ══════════════════════════════════════════════════════════════════════════════

def test_tipo_curso_z_significativo():
    dados = _tabela("tipo_de_curso", {
        "FIC":         (5000, 5000),
        "Técnico":     (2000, 8000),
        "Tecnólogo":   (1500, 8500),
        "Bacharelado": (1000, 9000),
    })
    resultado = calcular_teste_z("tipo_de_curso", dados, "Tipo de Curso")
    assert resultado["significativo"] is True

def test_tipo_oferta_texto_menciona_percentual():
    """O texto deve conter '%' para indicar as taxas."""
    dados = _tabela("tipo_de_oferta", {
        "Concomitante": (2000, 8000),
        "Subsequente":  (4000, 6000),
    })
    resultado = calcular_teste_z("tipo_de_oferta", dados, "Tipo de Oferta")
    assert "%" in resultado["texto"]


# ══════════════════════════════════════════════════════════════════════════════
# REGIÃO / UF
# ══════════════════════════════════════════════════════════════════════════════

def test_regiao_z_significativo():
    dados = _tabela("regiao", {
        "Norte":        (5000, 5000),
        "Nordeste":     (4500, 5500),
        "Centro-Oeste": (2500, 7500),
        "Sudeste":      (1500, 8500),
        "Sul":          (1000, 9000),
    })
    resultado = calcular_teste_z("regiao", dados, "Região")
    assert resultado["significativo"] is True

def test_uf_z_significativo():
    dados = _tabela("uf", {
        "AM": (4000, 6000),
        "SP": (1000, 9000),
        "BA": (3500, 6500),
        "RS": (1200, 8800),
    })
    resultado = calcular_teste_z("uf", dados, "UF")
    assert resultado["significativo"] is True

def test_regiao_z_nao_significativo():
    dados = _tabela("regiao", {
        "Norte":    (2000, 8000),
        "Nordeste": (2000, 8000),
        "Sudeste":  (2000, 8000),
        "Sul":      (2000, 8000),
    })
    resultado = calcular_teste_z("regiao", dados, "Região")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# Casos de borda
# ══════════════════════════════════════════════════════════════════════════════

def test_dados_vazios():
    resultado = calcular_teste_z("cat", [], "Vazio")
    assert resultado["significativo"] is False
    assert "insuficientes" in resultado["texto"].lower()

def test_dados_com_um_elemento():
    dados = [{"cat": "A", "evadidos": 100, "mantidos": 900}]
    resultado = calcular_teste_z("cat", dados, "Um item")
    assert resultado["significativo"] is False

def test_total_zero_ignorado():
    """Grupo com n=0 deve ser ignorado sem quebrar."""
    dados = [
        {"cat": "A", "evadidos": 0,    "mantidos": 0},
        {"cat": "B", "evadidos": 2000, "mantidos": 8000},
        {"cat": "C", "evadidos": 4000, "mantidos": 6000},
    ]
    resultado = calcular_teste_z("cat", dados, "Total zero")
    assert "coluna" in resultado

def test_proporcoes_identicas_erro_padrao_zero():
    """Proporções idênticas → Z = 0 → p = 1 → não significativo."""
    dados = _tabela("cat", {
        "A": (5000, 5000),
        "B": (5000, 5000),
    })
    resultado = calcular_teste_z("cat", dados, "Erro padrão zero")
    assert resultado["significativo"] is False
    assert resultado["z_stat"] == 0.0
    assert resultado["p_value"] == 1.0

def test_z_stat_positivo_quando_p1_maior():
    """Z deve ser positivo quando p1 (maior risco) > p2 (menor risco)."""
    dados = _tabela("cat", {
        "Alto": (6000, 4000),
        "Baixo":(1000, 9000),
    })
    resultado = calcular_teste_z("cat", dados, "Sinal Z")
    assert resultado["z_stat"] > 0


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
    dados = [
        {coluna: "Cat A", "evadidos": 1000, "mantidos": 9000},
        {coluna: "Cat B", "evadidos": 3000, "mantidos": 7000},
    ]
    resultado = calcular_teste_z(coluna, dados, label)
    assert {"coluna", "significativo", "z_stat", "p_value", "p1", "p2",
            "grupo_maior", "grupo_menor", "texto"} <= resultado.keys()
    assert isinstance(resultado["significativo"], bool)
    assert resultado["coluna"] == label