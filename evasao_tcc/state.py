"""
state.py
--------
Estado global reativo do Dashboard de Matrículas & Evasão.

Responsabilidades:
- Carregar e expor as opções de filtro a partir do banco de dados.
- Gerenciar o estado temporário (seleção no Drawer) e o estado aplicado.
- Calcular e expor vars derivadas (KPIs, dados de gráfico, tabela).
- Orquestrar cálculos estatísticos de dependência.
"""

import reflex as rx
from .dal import MatriculasDAL
from config.constants import FILTROS_CONFIG
import sys

sys.path.insert(0, 'C:/Users/joaov/OneDrive - Joao/Documentos/Faculdade/TCC/evasao_tcc')

dal = MatriculasDAL()

class GlobalState(rx.State):
    is_loading: bool = False
    is_applying: bool = False
    drawer_aberto: bool = False
    
    # Variáveis de controle do Modal Estatístico
    modal_stats_aberto: bool = False
    is_calculating_stats: bool = False
    resultados_estatisticos: list[dict] = []
    tipo_teste_ativo: str = ""
    titulo_modal: str = ""

    opcoes_filtros: dict[str, list[str]] = {}
    temp_selecionados: dict[str, list[str]] = {}
    labels_dinamicos: dict[str, str] = {}
    selected_filtros: dict[str, list[str]] = {}
    dropdown_aberto: dict[str, bool] = {}

    anos: list[str] = []
    sexos: list[str] = []
    rendas: list[str] = []
    faixas_etarias: list[str] = []

    def set_drawer_aberto(self, valor: bool):
        self.drawer_aberto = valor

    def set_modal_stats_aberto(self, valor: bool):
        self.modal_stats_aberto = valor

    def load_initial_filters(self):
        try:
            for f in FILTROS_CONFIG:
                col = f["coluna"]
                opcoes = []
                
                for r in dal.get_filter_options(col):
                    val = r[0] if isinstance(r, tuple) else r
                    if val is not None:
                        opcoes.append(str(val))
                        
                self.opcoes_filtros[col] = opcoes
                self.temp_selecionados[col] = []
                self.selected_filtros[col] = []
                self.labels_dinamicos[col] = "Todos"
                self.dropdown_aberto[col] = False

            self.anos = self.opcoes_filtros.get("ano", [])
            self.sexos = self.opcoes_filtros.get("sexo", [])
            self.rendas = self.opcoes_filtros.get("renda_familiar", [])
            self.faixas_etarias = self.opcoes_filtros.get("faixa_etaria", [])

        except Exception as e:
            print(f"[GlobalState] Erro ao carregar filtros iniciais: {e}")

    def open_drawer(self):
        self.drawer_aberto = True

    def close_drawer(self):
        self.drawer_aberto = False
        self.close_all_dropdowns()

    def toggle_dropdown(self, col_name: str):
        current = self.dropdown_aberto.get(col_name, False)
        for key in self.dropdown_aberto:
            self.dropdown_aberto[key] = False
        self.dropdown_aberto[col_name] = not current

    def close_all_dropdowns(self):
        for key in self.dropdown_aberto:
            self.dropdown_aberto[key] = False

    def toggle_filtro(self, col_name: str, value: str):
        current = self.temp_selecionados[col_name]
        if value in current:
            self.temp_selecionados[col_name] = [v for v in current if v != value]
        else:
            self.temp_selecionados[col_name] = current + [value]

        selecionados = self.temp_selecionados[col_name]
        if not selecionados:
            self.labels_dinamicos[col_name] = "Todos"
        elif len(selecionados) == 1:
            self.labels_dinamicos[col_name] = selecionados[0]
        else:
            self.labels_dinamicos[col_name] = f"{len(selecionados)} selecionados"

    def apply_filters(self):
        self.drawer_aberto = False
        self.is_applying = True
        self.close_all_dropdowns()
        yield

        for col in self.temp_selecionados:
            self.selected_filtros[col] = list(self.temp_selecionados[col])

        self.is_applying = False
        yield rx.toast("Filtros aplicados com sucesso!")

    def clear_filters(self):
        for f in FILTROS_CONFIG:
            col = f["coluna"]
            self.temp_selecionados[col] = []
            self.selected_filtros[col] = []
            self.labels_dinamicos[col] = "Todos"
            self.dropdown_aberto[col] = False

    # ---------------------------------------------------------------------------
    # Motor Estatístico Multi-Testes
    # ---------------------------------------------------------------------------
    def preparar_modal_estatistica(self, tipo_teste: str):
        """Disparado pelos botões da interface para abrir o modal e iniciar o loading."""
        self.tipo_teste_ativo = tipo_teste
        self.resultados_estatisticos = []
        self.modal_stats_aberto = True
        self.is_calculating_stats = True
        
        # Define o título do Modal com base no botão clicado
        if tipo_teste == "qui_quadrado":
            self.titulo_modal = "Qui-Quadrado e V de Cramer"
        elif tipo_teste == "odds_ratio":
            self.titulo_modal = "Odds Ratio (Razão de Chances)"
        elif tipo_teste == "cohen_d":
            self.titulo_modal = "D de Cohen (Diferença de Médias)"
        elif tipo_teste == "machine_learning":
            self.titulo_modal = "Importância de Atributos (Inteligência Artificial)"
            
        # O yield permite que o frontend abra o modal e mostre o spinner ANTES de travar a thread
        yield 
        yield GlobalState.executar_calculo_estatistico

    def executar_calculo_estatistico(self):
        """Roda a matemática no backend baseada no botão clicado."""
        try:
            resultados = []
            
            # --- Testes para Variáveis Categóricas (Qui-Quadrado e Odds Ratio) ---
            if self.tipo_teste_ativo in ["qui_quadrado", "odds_ratio"]:
                for config in FILTROS_CONFIG:
                    col = config["coluna"]
                    label = config["label"]
                    
                    if col == "ano": 
                        continue
                    
                    dados_brutos = dal.get_tabela_contingencia(col, self.selected_filtros)
                    dados_limpos = [{"evadidos": int(r["evadidos"] or 0), "mantidos": int(r["mantidos"] or 0), col: r[col]} for r in dados_brutos]
                    
                    if self.tipo_teste_ativo == "qui_quadrado":
                        from estatisticas.qui_quadrado import calcular_qui_quadrado
                        res = calcular_qui_quadrado(col, dados_limpos, label)
                    else:
                        from estatisticas.odds_ratio import calcular_odds_ratio
                        res = calcular_odds_ratio(col, dados_limpos, label)
                        
                    resultados.append(res)
                    
            # --- Teste D de Cohen (Numéricas) ---
            elif self.tipo_teste_ativo == "cohen_d":
                from estatisticas.cohen_d import calcular_cohen_d
                resultados.append(calcular_cohen_d("nota", {}, {}, "Variáveis Numéricas (Em breve)"))
                
            # --- Test Z ---
            elif self.tipo_teste_ativo == "teste_z":
                from estatisticas.teste_z import calcular_teste_z

                for config in FILTROS_CONFIG:
                    col = config["coluna"]
                    label = config["label"]

                    if col == "ano":
                        continue

                    dados_brutos = dal.get_tabela_contingencia(col, self.selected_filtros)
                    dados_limpos = [
                        {
                            "evadidos": int(r["evadidos"] or 0),
                            "mantidos": int(r["mantidos"] or 0),
                            col: r[col]
                        }
                        for r in dados_brutos
                    ]

                    res = calcular_teste_z(col, dados_limpos, label)
                    resultados.append(res)

            self.resultados_estatisticos = resultados

        except Exception as e:
            print(f"[ERRO ESTATISTICA]: {e}")
            self.resultados_estatisticos = [{"coluna": "Erro de Execução", "significativo": True, "texto": str(e)}]
        finally:
            self.is_calculating_stats = False
            yield

    # ---------------------------------------------------------------------------
    # Computed vars
    # ---------------------------------------------------------------------------
    @rx.var
    def dal_available(self) -> bool:
        try:
            return dal.db_instance.get_connection() is not None
        except Exception:
            return False

    @rx.var
    def kpi_stats(self) -> dict:
        if not self.dal_available:
            return {"matriculas": 0, "evadidos": 0}
        return dal.get_kpi_stats(self.selected_filtros)

    @rx.var
    def qtd_matriculas_total(self) -> int:
        return self.kpi_stats.get("matriculas", 0)

    @rx.var
    def qtd_evadidos_total(self) -> int:
        return self.kpi_stats.get("evadidos", 0)

    @rx.var
    def yoy_matriculas(self) -> str:
        anos_sel = self.selected_filtros.get("ano", [])
        if not self.dal_available or len(anos_sel) != 1:
            return ""
        try:
            prev_ano = str(int(anos_sel[0]) - 1)
            filtros_prev = dict(self.selected_filtros)
            filtros_prev["ano"] = [prev_ano]
            
            total_current = self.qtd_matriculas_total
            total_prev = dal.get_kpi_stats(filtros_prev).get("matriculas", 0)

            if total_prev == 0:
                return "Sem base anterior"
            yoy = ((total_current - total_prev) / total_prev) * 100
            prefix = "+" if yoy > 0 else ""
            return f"{prefix}{yoy:.1f}% vs. {prev_ano}"
        except Exception:
            return ""

    @rx.var
    def df_evolucao_data(self) -> list[dict]:
        if not self.dal_available:
            return []
            
        data = dal.get_distribuicao_por_coluna("ano", self.selected_filtros)
        
        return [
            {
                "ano": str(row.get("ano", "")),
                "Matrículas": row.get("total", 0),
                "Evasões": row.get("evadidos", 0)
            }
            for row in data
        ]

    @rx.var
    def df_renda_tabela(self) -> list[dict]:
        if not self.dal_available:
            return []
            
        data = dal.get_distribuicao_por_coluna("renda_familiar", self.selected_filtros)
        rows = []
        
        for row in data:
            total = row.get("total", 0)
            evasoes = row.get("evadidos", 0)
            taxa = (evasoes / total * 100) if total > 0 else 0
            
            rows.append({
                "Renda Familiar": str(row.get("renda_familiar", "")),
                "Total": f"{total:,}".replace(",", "."),
                "Qtd Evasões": f"{evasoes:,}".replace(",", "."),
                "% Taxa": f"{taxa:.1f}%"
            })
        return rows

    # Formatadores Auxiliares para o UI
    @rx.var
    def qtd_matriculas_fmt(self) -> str:
        return f"{self.qtd_matriculas_total:,}".replace(",", ".")

    @rx.var
    def qtd_evadidos_fmt(self) -> str:
        return f"{self.qtd_evadidos_total:,}".replace(",", ".")

    @rx.var
    def taxa_evasao_percent(self) -> str:
        total = self.qtd_matriculas_total
        evadidos = self.qtd_evadidos_total
        if total == 0:
            return "0.0%"
        return f"{(evadidos / total) * 100:.1f}%"

    @rx.var
    def yoy_is_positive(self) -> bool:
        return "+" in self.yoy_matriculas