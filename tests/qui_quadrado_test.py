# test_qui_quadrado.py
import pytest
from estatisticas.qui_quadrado import calcular_qui_quadrado


# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def _tabela(coluna: str, grupos: dict[str, tuple[int, int]]) -> list[dict]:
    """
    Monta a lista de dicts no formato esperado pela função.

    grupos = { "categoria": (evadidos, nao_evadidos), ... }

    Exemplo:
        _tabela("sexo", {"Masculino": (300, 700), "Feminino": (150, 850)})
    """
    return [
        {coluna: cat, "evadidos": ev, "nao_evadidos": nao}
        for cat, (ev, nao) in grupos.items()
    ]


# ══════════════════════════════════════════════════════════════════════════════
# SEXO
# ══════════════════════════════════════════════════════════════════════════════

def test_sexo_associacao_significativa():
    """Homens com taxa de evasão muito maior → deve ser significativo."""
    dados = _tabela("sexo", {
        "Masculino": (400, 600),
        "Feminino":  (100, 900),
    })
    resultado = calcular_qui_quadrado("sexo", dados, "Sexo")
    assert resultado["significativo"] is True

def test_sexo_sem_associacao():
    """Mesma taxa de evasão entre sexos → não significativo."""
    dados = _tabela("sexo", {
        "Masculino": (200, 800),
        "Feminino":  (200, 800),
    })
    resultado = calcular_qui_quadrado("sexo", dados, "Sexo")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# COR / RAÇA
# ══════════════════════════════════════════════════════════════════════════════

def test_cor_raca_associacao_significativa():
    """Distribuição desigual de evasão por raça → significativo."""
    dados = _tabela("cor_raca", {
        "Preta":   (350, 150),
        "Branca":  (100, 900),
        "Parda":   (300, 700),
        "Amarela": ( 50, 950),
    })
    resultado = calcular_qui_quadrado("cor_raca", dados, "Cor / Raça")
    assert resultado["significativo"] is True

def test_cor_raca_retorna_forca():
    """O campo 'texto' deve conter a força da associação."""
    dados = _tabela("cor_raca", {
        "Preta":  (350, 150),
        "Branca": (100, 900),
    })
    resultado = calcular_qui_quadrado("cor_raca", dados, "Cor / Raça")
    assert any(f in resultado["texto"] for f in ("forte", "moderada", "fraca"))


# ══════════════════════════════════════════════════════════════════════════════
# FAIXA ETÁRIA / IDADE
# ══════════════════════════════════════════════════════════════════════════════

def test_faixa_etaria_associacao_significativa():
    """Jovens com evasão muito maior que adultos → significativo."""
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (500, 500),
        "18 a 24 anos":     (400, 600),
        "25 a 29 anos":     (150, 850),
        "30 anos ou mais":  ( 50, 950),
    })
    resultado = calcular_qui_quadrado("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is True

def test_faixa_etaria_sem_associacao():
    dados = _tabela("faixa_etaria", {
        "Menos de 18 anos": (200, 800),
        "18 a 24 anos":     (200, 800),
        "25 a 29 anos":     (200, 800),
        "30 anos ou mais":  (200, 800),
    })
    resultado = calcular_qui_quadrado("faixa_etaria", dados, "Faixa Etária")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# RENDA FAMILIAR
# ══════════════════════════════════════════════════════════════════════════════

def test_renda_familiar_associacao_significativa():
    """Renda baixa com evasão muito maior → significativo."""
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (600, 400),
        "0,5 a 1 SM":      (400, 600),
        "1 a 1,5 SM":      (200, 800),
        "Acima de 1,5 SM": ( 80, 920),
    })
    resultado = calcular_qui_quadrado("renda_familiar", dados, "Renda Familiar")
    assert resultado["significativo"] is True

def test_renda_familiar_forca_forte():
    """Diferença extrema de evasão entre faixas de renda → força forte."""
    dados = _tabela("renda_familiar", {
        "Até 0,5 SM":      (900, 100),
        "Acima de 1,5 SM": ( 50, 950),
    })
    resultado = calcular_qui_quadrado("renda_familiar", dados, "Renda Familiar")
    assert "forte" in resultado["texto"].lower()


# ══════════════════════════════════════════════════════════════════════════════
# TURNO
# ══════════════════════════════════════════════════════════════════════════════

def test_turno_associacao_significativa():
    """Noturno com evasão muito maior → significativo."""
    dados = _tabela("turno", {
        "Matutino":  (100, 900),
        "Vespertino":(120, 880),
        "Noturno":   (450, 550),
        "Integral":  ( 80, 920),
    })
    resultado = calcular_qui_quadrado("turno", dados, "Turno")
    assert resultado["significativo"] is True

def test_turno_sem_associacao():
    dados = _tabela("turno", {
        "Matutino":  (200, 800),
        "Vespertino":(200, 800),
        "Noturno":   (200, 800),
    })
    resultado = calcular_qui_quadrado("turno", dados, "Turno")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# MODALIDADE DE ENSINO
# ══════════════════════════════════════════════════════════════════════════════

def test_modalidade_associacao_significativa():
    """EAD com evasão muito maior que presencial → significativo."""
    dados = _tabela("modalidade_de_ensino", {
        "Presencial": (150, 850),
        "EAD":        (500, 500),
    })
    resultado = calcular_qui_quadrado("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is True

def test_modalidade_sem_associacao():
    dados = _tabela("modalidade_de_ensino", {
        "Presencial": (300, 700),
        "EAD":        (300, 700),
    })
    resultado = calcular_qui_quadrado("modalidade_de_ensino", dados, "Modalidade de Ensino")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# TIPO DE CURSO / OFERTA
# ══════════════════════════════════════════════════════════════════════════════

def test_tipo_curso_associacao_significativa():
    dados = _tabela("tipo_de_curso", {
        "FIC":         (500, 500),
        "Técnico":     (200, 800),
        "Tecnólogo":   (150, 850),
        "Bacharelado": (100, 900),
    })
    resultado = calcular_qui_quadrado("tipo_de_curso", dados, "Tipo de Curso")
    assert resultado["significativo"] is True

def test_tipo_oferta_retorna_texto_valido():
    dados = _tabela("tipo_de_oferta", {
        "Concomitante": (200, 800),
        "Integrado":    (100, 900),
        "Subsequente":  (350, 650),
    })
    resultado = calcular_qui_quadrado("tipo_de_oferta", dados, "Tipo de Oferta")
    assert isinstance(resultado["texto"], str)
    assert len(resultado["texto"]) > 0


# ══════════════════════════════════════════════════════════════════════════════
# REGIÃO / UF / MUNICÍPIO
# ══════════════════════════════════════════════════════════════════════════════

def test_regiao_associacao_significativa():
    """Regiões com taxas de evasão muito diferentes → significativo."""
    dados = _tabela("regiao", {
        "Norte":     (500, 500),
        "Nordeste":  (450, 550),
        "Centro-Oeste": (250, 750),
        "Sudeste":   (150, 850),
        "Sul":       (100, 900),
    })
    resultado = calcular_qui_quadrado("regiao", dados, "Região")
    assert resultado["significativo"] is True

def test_uf_associacao_significativa():
    dados = _tabela("uf", {
        "AM": (400, 600),
        "SP": (100, 900),
        "RJ": (200, 800),
        "BA": (350, 650),
        "RS": (120, 880),
    })
    resultado = calcular_qui_quadrado("uf", dados, "UF")
    assert resultado["significativo"] is True

def test_regiao_sem_associacao():
    dados = _tabela("regiao", {
        "Norte":    (200, 800),
        "Nordeste": (200, 800),
        "Sudeste":  (200, 800),
        "Sul":      (200, 800),
    })
    resultado = calcular_qui_quadrado("regiao", dados, "Região")
    assert resultado["significativo"] is False


# ══════════════════════════════════════════════════════════════════════════════
# Sanidade geral: todas as colunas retornam schema correto
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("coluna,label", [
    ("sexo",               "Sexo"),
    ("cor_raca",           "Cor / Raça"),
    ("faixa_etaria",       "Faixa Etária"),
    ("renda_familiar",     "Renda Familiar"),
    ("turno",              "Turno"),
    ("modalidade_de_ensino", "Modalidade de Ensino"),
    ("tipo_de_curso",      "Tipo de Curso"),
    ("regiao",             "Região"),
])
def test_schema_retorno(coluna, label):
    """Todas as colunas devem retornar dict com as chaves obrigatórias."""
    dados = [
        {coluna: "Cat A", "evadidos": 100, "nao_evadidos": 900},
        {coluna: "Cat B", "evadidos": 200, "nao_evadidos": 800},
    ]
    resultado = calcular_qui_quadrado(coluna, dados, label)
    assert {"coluna", "significativo", "texto"} <= resultado.keys()
    assert isinstance(resultado["significativo"], bool)
    assert resultado["coluna"] == label