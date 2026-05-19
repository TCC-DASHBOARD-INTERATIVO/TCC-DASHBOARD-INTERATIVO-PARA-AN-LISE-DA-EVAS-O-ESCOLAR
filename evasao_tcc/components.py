"""
components.py
-------------
Módulo de componentes de interface do Dashboard de Matrículas & Evasão.

Todos os componentes são stateless — recebem dados do GlobalState via reatividade
do Reflex. Isso mantém uma separação clara entre lógica de negócio (state.py) e
apresentação (components.py).
"""

import reflex as rx
from .state import GlobalState
from config.constants import FILTROS_CONFIG

# Constantes de Cores
GRAY      = "#6B7280"
BORDER    = "#E5E7EB"
BG        = "#F9FAFB"
WHITE     = "#FFFFFF"
TEXT_DARK = "#111827"
TEXT_MID  = "#374151"
ACCENT    = "#6366F1"
RED       = "#EF4444"
GREEN     = "#10B981"
AMBER     = "#F59E0B"

class UI:

    @staticmethod
    def header():
        """Cabeçalho superior com título e status de conexão."""
        return rx.hstack(
            rx.vstack(
                rx.text("Dashboard de Educação", size="1", weight="medium", color=GRAY),
                rx.heading("Matrículas & Evasão", size="7", weight="bold", color=TEXT_DARK),
                spacing="0",
            ),
            rx.spacer(),
            rx.hstack(
                rx.cond(
                    ~GlobalState.dal_available,
                    rx.hstack(
                        rx.icon("wifi-off", size=14, color=RED),
                        rx.text("Banco desconectado", size="1", color=RED),
                        spacing="1",
                        align="center",
                    ),
                    rx.hstack(
                        rx.icon("database", size=14, color=GREEN),
                        rx.text("Conectado", size="1", color=GREEN),
                        spacing="1",
                        align="center",
                    ),
                ),
                rx.button(
                    rx.icon("refresh-cw", size=14),
                    "Atualizar",
                    on_click=GlobalState.load_initial_filters,
                    variant="outline",
                    size="2",
                    color_scheme="gray",
                ),
                spacing="4",
                align="center",
            ),
            width="100%",
            align="center",
            padding_x="8",
            padding_y="5",
            background=WHITE,
            border_bottom=f"1px solid {BORDER}",
        )

    @staticmethod
    def painel_estatistico():
        """Grupo de botões para os testes estatísticos."""
        def card_teste(titulo, descricao_tooltip, id_teste, icon):
            return rx.box(
                rx.hstack(
                    rx.box(
                        rx.icon(icon, size=24, color=ACCENT),
                        padding="3",
                        background=f"{ACCENT}15",
                        border_radius="8px",
                    ),
                    rx.vstack(
                        rx.hstack(
                            rx.text(titulo, weight="bold", size="3", color=TEXT_DARK),
                            rx.tooltip(
                                rx.icon("help-circle", size=14, color=GRAY, cursor="pointer"),
                                content=descricao_tooltip,
                            ),
                            align="center",
                        ),
                        rx.button(
                            "Executar Análise",
                            size="1",
                            variant="soft",
                            color_scheme="indigo",
                            on_click=lambda: GlobalState.preparar_modal_estatistica(id_teste),
                        ),
                        spacing="1",
                    ),
                    spacing="3",
                    align="center",
                ),
                padding="5",
                background=WHITE,
                border=f"1px solid {BORDER}",
                border_radius="12px",
                flex="1",
                _hover={"border_color": ACCENT},
                transition="all 0.2s ease",
            )

        return rx.vstack(
            rx.text("LABORATÓRIO ANALÍTICO", size="1", weight="medium", color=GRAY, letter_spacing="0.05em"),
            rx.hstack(
                card_teste(
                    "Força da Relação",
                    "Qui-Quadrado e V de Cramer: Mede matematicamente se existe relação real entre as variáveis e a evasão.",
                    "qui_quadrado",
                    "calculator",
                ),
                card_teste(
                    "Razão de Risco",
                    "Odds Ratio: Identifica o grupo de pior cenário e mostra quantas vezes mais risco eles têm em relação ao melhor grupo.",
                    "odds_ratio",
                    "trending-up",
                ),

                card_teste(
                    "Diferença de Proporções",
                    "Teste Z: Compara a taxa de evasão entre o grupo com maior risco e o com menor risco. Confirma se a diferença observada é real ou pode ser coincidência.",
                    "teste_z",
                    "scale",
                ),
                spacing="4",
                width="100%",
                align="stretch",
            ),
            width="100%",
            padding_top="4",
            padding_bottom="4",
        )

    @staticmethod
    def modal_estatisticas():
        """Modal dinâmico para exibição dos resultados dos testes selecionados."""

        descricao_padrao = rx.text(
            "Baseado nos filtros aplicados na tela principal, os resultados abaixo "
            "representam o comportamento do modelo analítico.",
            size="2",
            color=GRAY,
            padding_bottom="4",
        )

        descricao_teste_z = rx.vstack(
            rx.text(
                "Para cada variável, comparamos o grupo com maior taxa de evasão "
                "contra o grupo com menor taxa.",
                size="2",
                color=GRAY,
            ),
            rx.text(
                "Resultados em vermelho indicam que a diferença é real — não é coincidência estatística.",
                size="2",
                color=GRAY,
            ),
            spacing="1",
            padding_bottom="4",
        )

        return rx.dialog.root(
            rx.dialog.content(
                rx.vstack(
                    rx.hstack(
                        rx.heading(GlobalState.titulo_modal, size="5", color=TEXT_DARK),
                        rx.spacer(),
                        rx.dialog.close(
                            rx.icon_button(rx.icon("x", size=20), variant="ghost", color_scheme="gray")
                        ),
                        width="100%",
                        align="center",
                        padding_bottom="2",
                        border_bottom=f"1px solid {BORDER}",
                    ),
                    rx.cond(
                        GlobalState.is_calculating_stats,
                        rx.vstack(
                            rx.spinner(size="3", color=ACCENT),
                            rx.text("Executando cálculos...", color=GRAY),
                            align="center",
                            justify="center",
                            height="200px",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.cond(
                                GlobalState.tipo_teste_ativo == "teste_z",
                                descricao_teste_z,
                                descricao_padrao,
                            ),
                            rx.foreach(
                                GlobalState.resultados_estatisticos,
                                lambda res: rx.box(
                                    rx.hstack(
                                        rx.box(
                                            rx.cond(
                                                res["significativo"],
                                                rx.icon("alert-circle", color=RED, size=20),
                                                rx.icon("info", color=GRAY, size=20),
                                            ),
                                            padding_right="3",
                                        ),
                                        rx.vstack(
                                            rx.text(res["coluna"], weight="bold", size="3", color=TEXT_DARK),
                                            rx.text(res["texto"], size="2", color=TEXT_MID),
                                            spacing="1",
                                            width="100%",
                                        ),
                                        align="start",
                                    ),
                                    background=rx.cond(res["significativo"], f"{RED}15", BG),
                                    border=f"1px solid {rx.cond(res['significativo'], f'{RED}40', BORDER)}",
                                    border_radius="8px",
                                    padding="4",
                                    width="100%",
                                    margin_bottom="3",
                                ),
                            ),
                            width="100%",
                            max_height="60vh",
                            overflow_y="auto",
                        ),
                    ),
                ),
                max_width="700px",
                background=WHITE,
            ),
            open=GlobalState.modal_stats_aberto,
            on_open_change=GlobalState.set_modal_stats_aberto,
        )

    @staticmethod
    def select_filter(label: str, col_name: str):
        """Dropdown customizado para seleção múltipla de filtros."""
        return rx.vstack(
            rx.text(
                label,
                size="1",
                weight="medium",
                color=GRAY,
                letter_spacing="0.05em",
            ),
            rx.box(
                rx.hstack(
                    rx.text(
                        GlobalState.labels_dinamicos[col_name],
                        size="2",
                        color=TEXT_DARK,
                        flex="1",
                    ),
                    rx.cond(
                        GlobalState.dropdown_aberto[col_name],
                        rx.icon("chevron-up", size=14, color=GRAY),
                        rx.icon("chevron-down", size=14, color=GRAY),
                    ),
                    width="100%",
                    align="center",
                    justify="between",
                    padding_x="3",
                    padding_y="2",
                    border=f"1px solid {BORDER}",
                    border_radius="8px",
                    background=WHITE,
                    cursor="pointer",
                    _hover={"border_color": ACCENT, "background": BG},
                    on_click=GlobalState.toggle_dropdown(col_name),
                ),
                rx.cond(
                    GlobalState.dropdown_aberto[col_name],
                    rx.box(
                        rx.vstack(
                            rx.foreach(
                                GlobalState.opcoes_filtros[col_name],
                                lambda item: rx.hstack(
                                    rx.checkbox(
                                        checked=GlobalState.temp_selecionados[col_name].contains(item),
                                        on_change=lambda _checked: GlobalState.toggle_filtro(col_name, item),
                                        color_scheme="indigo",
                                        size="2",
                                    ),
                                    rx.text(item, size="2", color=TEXT_DARK),
                                    spacing="2",
                                    align="center",
                                    width="100%",
                                    padding_y="2",
                                    padding_x="3",
                                    border_radius="6px",
                                    cursor="pointer",
                                    _hover={"background": BG},
                                ),
                            ),
                            spacing="0",
                            width="100%",
                            padding_y="1",
                        ),
                        position="absolute",
                        top="calc(100% + 4px)",
                        left="0",
                        right="0",
                        background=WHITE,
                        border=f"1px solid {BORDER}",
                        border_radius="8px",
                        box_shadow="0 4px 16px rgba(0,0,0,0.10)",
                        max_height="200px",
                        overflow_y="auto",
                        z_index="200",
                    ),
                ),
                position="relative",
                width="100%",
            ),
            spacing="1",
            align="start",
            width="100%",
        )

    @staticmethod
    def filter_panel():
        """Painel lateral (Drawer) para refinamento de dados via filtros."""
        return rx.box(
            rx.hstack(
                rx.drawer.root(
                    rx.drawer.trigger(
                        rx.button(
                            rx.icon("sliders-horizontal", size=16),
                            "Filtros",
                            size="2",
                            variant="surface",
                            color_scheme="indigo",
                            on_click=GlobalState.open_drawer,
                        ),
                    ),
                    rx.drawer.overlay(z_index="100"),
                    rx.drawer.portal(
                        rx.drawer.content(
                            rx.vstack(
                                rx.hstack(
                                    rx.heading("Filtros", size="5", color=TEXT_DARK),
                                    rx.spacer(),
                                    rx.drawer.close(
                                        rx.icon_button(
                                            rx.icon("x", size=20),
                                            variant="ghost",
                                            color_scheme="gray",
                                            size="2",
                                            on_click=GlobalState.close_drawer,
                                        ),
                                    ),
                                    width="100%",
                                    align="center",
                                    padding_bottom="4",
                                    border_bottom=f"1px solid {BORDER}",
                                ),
                                rx.vstack(
                                    rx.foreach(
                                        FILTROS_CONFIG,
                                        lambda f: UI.select_filter(
                                            f["label"],
                                            f["coluna"],
                                        ),
                                    ),
                                    spacing="5",
                                    width="100%",
                                    padding_y="4",
                                    flex="1",
                                    overflow_y="auto",
                                ),
                                rx.hstack(
                                    rx.drawer.close(
                                        rx.button(
                                            "Cancelar",
                                            variant="outline",
                                            color_scheme="gray",
                                            size="3",
                                            width="100%",
                                            style={"color": TEXT_DARK},
                                            on_click=GlobalState.close_drawer,
                                        ),
                                    ),
                                    rx.button(
                                        "Aplicar",
                                        on_click=GlobalState.apply_filters,
                                        color_scheme="indigo",
                                        size="3",
                                        width="100%",
                                        disabled=GlobalState.is_applying,
                                    ),
                                    width="100%",
                                    spacing="3",
                                    padding_top="4",
                                    border_top=f"1px solid {BORDER}",
                                ),
                                height="100%",
                                align="stretch",
                            ),
                            top="0",
                            right="0",
                            height="100%",
                            width=["100%", "350px"],
                            padding="6",
                            background_color=WHITE,
                            box_shadow="lg",
                        ),
                    ),
                    direction="right",
                    dismissible=False,
                    open=GlobalState.drawer_aberto,
                    on_open_change=GlobalState.set_drawer_aberto,
                ),
                rx.text(
                    "Use o botão ao lado para refinar os dados do dashboard.",
                    size="2",
                    color=GRAY,
                ),
                spacing="4",
                align="center",
            ),
            padding_x="8",
            padding_y="4",
            background=WHITE,
            border_bottom=f"1px solid {BORDER}",
            width="100%",
        )

    @staticmethod
    def kpi_card(title, value, subtitle=None, icon_name="hash", accent=ACCENT):
        """Card de exibição de métricas numéricas (KPIs)."""
        return rx.box(
            rx.vstack(
                rx.hstack(
                    rx.box(
                        rx.icon(icon_name, size=16, color=accent),
                        padding="3",
                        background=f"{accent}15",
                        border_radius="8px",
                    ),
                    rx.spacer(),
                    rx.cond(
                        GlobalState.yoy_matriculas != "",
                        rx.text(
                            GlobalState.yoy_matriculas,
                            size="1",
                            color=rx.cond(GlobalState.yoy_is_positive, GREEN, RED),
                        ),
                        rx.fragment(),
                    ) if subtitle is not None else rx.fragment(),
                    width="100%",
                    align="center",
                ),
                rx.text(value, size="8", weight="bold", color=TEXT_DARK),
                rx.text(title, size="1", weight="medium", color=GRAY),
                spacing="2",
                align="start",
                width="100%",
                padding_top="4",
            ),
            padding="8",
            background=WHITE,
            border=f"1px solid {BORDER}",
            border_radius="16px",
            flex="1",
            _hover={"box_shadow": "0 4px 12px rgba(0,0,0,0.06)"},
            transition="box-shadow 0.2s ease",
        )

    @staticmethod
    def evolution_chart():
        """Gráfico principal exibindo a evolução temporal das matrículas vs evasões."""
        return rx.box(
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.text(
                            "EVOLUÇÃO ANUAL",
                            size="1",
                            weight="medium",
                            color=GRAY,
                            letter_spacing="0.05em",
                        ),
                        rx.heading(
                            "Matrículas vs Evasões",
                            size="4",
                            weight="bold",
                            color=TEXT_DARK,
                        ),
                        spacing="0",
                    ),
                    rx.spacer(),
                    width="100%",
                    align="center",
                    padding_left="8",
                    padding_right="6",
                    padding_top="8",
                    padding_bottom="2",
                ),
                rx.recharts.composed_chart(
                    rx.recharts.cartesian_grid(
                        stroke_dasharray="3 3",
                        stroke="#F3F4F6",
                    ),
                    rx.recharts.x_axis(
                        data_key="ano",
                        tick={"fill": GRAY, "fontSize": 12},
                    ),
                    rx.recharts.y_axis(
                        tick={"fill": GRAY, "fontSize": 12},
                    ),
                    rx.recharts.legend(),
                    rx.recharts.bar(
                        data_key="Matrículas",
                        fill=ACCENT,
                        opacity=0.85,
                    ),
                    rx.recharts.line(
                        data_key="Evasões",
                        stroke=RED,
                        stroke_width=2,
                        dot={"fill": RED, "r": 4},
                    ),
                    data=GlobalState.df_evolucao_data,
                    width="100%",
                    height=300,
                ),
                spacing="0",
                align="stretch",
                padding_bottom="4",
            ),
            background=WHITE,
            border=f"1px solid {BORDER}",
            border_radius="16px",
        )

    @staticmethod
    def renda_table():
        """Tabela analítica cruzando a taxa de evasão por grupos de renda."""
        header_style = {"size": "1", "weight": "medium", "color": GRAY}
        return rx.box(
            rx.vstack(
                rx.vstack(
                    rx.text(
                        "DETALHAMENTO",
                        size="1",
                        weight="medium",
                        color=GRAY,
                        letter_spacing="0.05em",
                    ),
                    rx.heading(
                        "Por Renda Familiar",
                        size="4",
                        weight="bold",
                        color=TEXT_DARK,
                    ),
                    spacing="0",
                    padding_left="8",
                    padding_right="6",
                    padding_top="8",
                    padding_bottom="4",
                ),
                rx.table.root(
                    rx.table.header(
                        rx.table.row(
                            rx.table.column_header_cell(
                                rx.text("Renda Familiar", **header_style)
                            ),
                            rx.table.column_header_cell(
                                rx.text("Total Matrículas", **header_style),
                                justify="end",
                            ),
                            rx.table.column_header_cell(
                                rx.text("Qtd Evasões", **header_style),
                                justify="end",
                            ),
                            rx.table.column_header_cell(
                                rx.text("% Taxa", **header_style),
                                justify="end",
                            ),
                        ),
                    ),
                    rx.table.body(
                        rx.foreach(
                            GlobalState.df_renda_tabela,
                            lambda row: rx.table.row(
                                rx.table.row_header_cell(
                                    rx.text(row["Renda Familiar"], size="2", color=TEXT_MID)
                                ),
                                rx.table.cell(
                                    rx.text(row["Total"], size="2", color=TEXT_MID),
                                    justify="end",
                                ),
                                rx.table.cell(
                                    rx.text(row["Qtd Evasões"], size="2", color=TEXT_MID),
                                    justify="end",
                                ),
                                rx.table.cell(
                                    rx.badge(
                                        row["% Taxa"],
                                        color_scheme="red",
                                        variant="soft",
                                        size="1",
                                    ),
                                    justify="end",
                                ),
                                _hover={"background": BG},
                            ),
                        ),
                    ),
                    width="100%",
                    variant="ghost",
                    size="2",
                ),
                spacing="0",
                align="stretch",
                padding_bottom="6",
            ),
            background=WHITE,
            border=f"1px solid {BORDER}",
            border_radius="16px",
        )