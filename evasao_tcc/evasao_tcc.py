"""
evasao_tcc.py
-------------
Ponto de entrada da aplicação Reflex.

Define a página principal do dashboard e registra o app com o tema global.
O overlay de loading cobre toda a tela enquanto GlobalState.is_applying for
True, exibindo o spinner durante o processamento dos filtros após o Drawer
fechar. O carregamento inicial dos filtros é disparado via on_load.
"""

import reflex as rx
from .components import UI
from .state import GlobalState

def index() -> rx.Component:
    return rx.box(
        UI.header(),
        UI.filter_panel(),
        UI.modal_estatisticas(), # O modal estatístico precisa estar instanciado na árvore principal
        rx.cond(
            GlobalState.is_applying,
            rx.box(
                rx.vstack(
                    rx.spinner(size="3", color="#6366F1"),
                    rx.text("Aplicando filtros...", size="2", color="#6366F1"),
                    spacing="3",
                    align="center",
                ),
                position="fixed",
                top="0",
                left="0",
                width="100vw",
                height="100vh",
                background="rgba(255,255,255,0.75)",
                z_index="999",
                display="flex",
                align_items="center",
                justify_content="center",
                backdrop_filter="blur(3px)",
            ),
        ),
        rx.cond(
            GlobalState.is_loading,
            rx.box(
                rx.spinner(size="3", color="#6366F1"),
                position="fixed",
                top="0",
                left="0",
                width="100vw",
                height="100vh",
                background="rgba(255,255,255,0.6)",
                z_index="998",
                display="flex",
                align_items="center",
                justify_content="center",
                backdrop_filter="blur(2px)",
            ),
        ),
        rx.box(
            rx.vstack(
                rx.hstack(
                    UI.kpi_card(
                        "Total de Matrículas",
                        GlobalState.qtd_matriculas_fmt,
                        subtitle=GlobalState.yoy_matriculas,
                        icon_name="users",
                        accent="#6366F1",
                    ),
                    UI.kpi_card(
                        "Total de Evasões",
                        GlobalState.qtd_evadidos_fmt,
                        icon_name="user-x",
                        accent="#EF4444",
                    ),
                    UI.kpi_card(
                        "Taxa de Evasão",
                        GlobalState.taxa_evasao_percent,
                        icon_name="percent",
                        accent="#F59E0B",
                    ),
                    spacing="5",
                    width="100%",
                    align="stretch",
                ),
                # Novo painel com os 4 botões de testes estatísticos
                UI.painel_estatistico(),
                
                UI.evolution_chart(),
                UI.renda_table(),
                spacing="5",
                align="stretch",
                width="100%",
            ),
            padding_x="8",
            padding_y="6",
            max_width="1400px",
            margin="0 auto",
            width="100%",
        ),
        background="#F9FAFB",
        min_height="100vh",
    )

app = rx.App(
    theme=rx.theme(appearance="light", accent_color="indigo"),
)

app.add_page(
    index,
    title="Dashboard de Educação",
    on_load=GlobalState.load_initial_filters,
)