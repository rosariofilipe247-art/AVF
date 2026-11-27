import flet as ft
from datetime import datetime

from views.componentes import (
    COR_VERDE_ESCURO,
    COR_VERDE_MEDIO,
    COR_VERDE_MENTA,
    COR_DOURADO,
    COR_DOURADO_CLARO,
    COR_ROSA_VIBRANTE,
    COR_ROSA_CLARO,
    COR_FUNDO,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
)


def construir_dashboard(page: ft.Page, usuario: dict, dados: dict = None, ao_trocar_aba=None):
    dados = dados or {}

    nome_usuario = usuario.get("nome", "Nutricionista")
    primeiro_nome = nome_usuario.strip().split(" ")[0]

    def obter_valor(chave, padrao=0):
        valor = dados.get(chave, padrao)
        return valor if valor is not None else padrao

    def abrir_aba(aba):
        if ao_trocar_aba:
            ao_trocar_aba(aba)

    meses = [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]

    dias_semana = [
        "Segunda-feira", "Terça-feira", "Quarta-feira",
        "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"
    ]

    hoje = datetime.now()
    data_extenso = f"{hoje.day:02d} de {meses[hoje.month - 1]} de {hoje.year}"
    dia_semana = dias_semana[hoje.weekday()]

    bloco_saudacao = ft.Column(
        spacing=2,
        controls=[
            ft.Text(
                f"Seja bem-vinda, Dra. {primeiro_nome}!",
                size=24,
                weight=ft.FontWeight.BOLD,
                color=COR_TEXTO,
            ),
            ft.Text(
                "Bem-vinda de volta ao seu painel de controle.",
                size=13,
                color=COR_TEXTO_SUAVE,
            ),
        ],
    )

    bloco_info_direita = ft.Row(
        spacing=16,
        wrap=True,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Row(
                spacing=8,
                controls=[
                    ft.Icon(ft.Icons.CALENDAR_TODAY_OUTLINED, color=COR_TEXTO, size=18),
                    ft.Column(
                        spacing=1,
                        controls=[
                            ft.Text(
                                data_extenso,
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COR_TEXTO,
                            ),
                            ft.Text(dia_semana, size=11, color=COR_TEXTO_SUAVE),
                        ],
                    ),
                ],
            ),
            ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=38,
                        height=38,
                        border_radius=19,
                        bgcolor=COR_DOURADO_CLARO,
                        border=ft.border.all(1.5, COR_DOURADO),
                        alignment=ft.alignment.center,
                        content=ft.Icon(ft.Icons.PERSON, color=COR_VERDE_ESCURO, size=22),
                    ),
                    ft.Column(
                        spacing=1,
                        controls=[
                            ft.Text(
                                nome_usuario,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                color=COR_TEXTO,
                            ),
                            ft.Text("Nutricionista", size=11, color=COR_TEXTO_SUAVE),
                        ],
                    ),
                ],
            ),
        ],
    )

    cabecalho = ft.Container(
        padding=ft.padding.only(bottom=10),
        content=ft.ResponsiveRow(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            run_spacing=12,
            controls=[
                ft.Container(col={"xs": 12, "md": 6}, content=bloco_saudacao),
                ft.Container(
                    col={"xs": 12, "md": 6},
                    alignment=ft.alignment.center_right,
                    content=bloco_info_direita,
                ),
            ],
        ),
    )

    def criar_card_indicador(
        titulo, valor, icone, cor_icone, cor_fundo, cor_borda, extra_widget=None
    ):
        linha_numero = [
            ft.Text(str(valor), size=24, weight=ft.FontWeight.BOLD, color=COR_TEXTO)
        ]

        if extra_widget:
            linha_numero.append(extra_widget)

        return ft.Container(
            padding=ft.padding.symmetric(horizontal=14, vertical=14),
            bgcolor=cor_fundo,
            border_radius=16,
            border=ft.border.all(1.5, cor_borda),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=8,
                color="#0C000000",
                offset=ft.Offset(0, 3),
            ),
            content=ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(icone, color=cor_icone, size=34),
                    ft.Column(
                        spacing=2,
                        expand=True,
                        controls=[
                            ft.Text(
                                titulo,
                                size=12,
                                weight=ft.FontWeight.W_600,
                                color=COR_TEXTO,
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=linha_numero,
                            ),
                        ],
                    ),
                ],
            ),
        )

    def badge_variacao(texto):
        return ft.Row(
            spacing=2,
            controls=[
                ft.Icon(ft.Icons.ARROW_UPWARD_ROUNDED, color="#1B7A43", size=13),
                ft.Text(texto, size=11, weight=ft.FontWeight.BOLD, color="#1B7A43"),
            ],
        )

    indicadores = ft.ResponsiveRow(
        spacing=12,
        run_spacing=12,
        controls=[
            ft.Container(
                col={"xs": 6, "md": 3},
                content=criar_card_indicador(
                    "Total de Pacientes",
                    obter_valor("total_pacientes"),
                    ft.Icons.GROUPS_ROUNDED,
                    COR_VERDE_ESCURO,
                    "#ECF6EE",
                    "#C6E2CC",
                    badge_variacao("+2%") if obter_valor("total_pacientes") else None,
                ),
            ),
            ft.Container(
                col={"xs": 6, "md": 3},
                content=criar_card_indicador(
                    "Avaliações Realizadas",
                    obter_valor("total_avaliacoes"),
                    ft.Icons.CHECK_CIRCLE_ROUNDED,
                    COR_VERDE_ESCURO,
                    "#FBF7EA",
                    "#E8DEC0",
                    badge_variacao("+12%") if obter_valor("total_avaliacoes") else None,
                ),
            ),
            ft.Container(
                col={"xs": 6, "md": 3},
                content=criar_card_indicador(
                    "Dietas Publicadas",
                    obter_valor("total_dietas"),
                    ft.Icons.ECO_ROUNDED,
                    COR_ROSA_VIBRANTE,
                    "#FDF0F5",
                    "#F4C7D8",
                    badge_variacao("+7%") if obter_valor("total_dietas") else None,
                ),
            ),
            ft.Container(
                col={"xs": 6, "md": 3},
                content=criar_card_indicador(
                    "Mensagens Não Lidas",
                    obter_valor("mensagens_nao_lidas"),
                    ft.Icons.EMAIL_ROUNDED,
                    COR_VERDE_ESCURO,
                    "#F8F6EE",
                    "#E2DDD0",
                    ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE, color=COR_ROSA_VIBRANTE, size=16),
                ),
            ),
        ],
    )
    
    def criar_cartao_com_topo_verde(titulo, icone, conteudo_corpo, widget_direita=None):
        itens_topo = [
            ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(icone, color="white", size=20),
                    ft.Text(titulo, size=16, weight=ft.FontWeight.BOLD, color="white"),
                ],
            )
        ]

        if widget_direita:
            itens_topo.append(widget_direita)

        return ft.Container(
            bgcolor="white",
            border_radius=16,
            border=ft.border.all(1.5, "#E2DDD0"),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=12,
                color="#10000000",
                offset=ft.Offset(0, 4),
            ),
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.Container(
                        bgcolor=COR_VERDE_ESCURO,
                        padding=ft.padding.symmetric(horizontal=16, vertical=11),
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            wrap=True,
                            controls=itens_topo,
                        ),
                    ),
                    conteudo_corpo,
                ],
            ),
        )

    evolucao = dados.get("evolucao", [])

    if not evolucao:
        pontos_grafico = [
            ft.LineChartDataPoint(0, 0),
            ft.LineChartDataPoint(1, 0),
            ft.LineChartDataPoint(2, 0),
            ft.LineChartDataPoint(3, 0),
            ft.LineChartDataPoint(4, 0),
            ft.LineChartDataPoint(5, 0),
        ]
        rotulos_x = ["Jun", "Jul", "Ago", "Set", "Out", "Nov"]
    else:
        pontos_grafico = [
            ft.LineChartDataPoint(i, float(item.get("valor", 0) or 0))
            for i, item in enumerate(evolucao)
        ]
        rotulos_x = [str(item.get("periodo", "")) for item in evolucao]

    grafico_linha = ft.LineChart(
        data_series=[
            ft.LineChartData(
                data_points=pontos_grafico,
                stroke_width=3.5,
                color="#1B7A43",
                curved=True,
                stroke_cap_round=True,
                below_line_gradient=ft.LinearGradient(
                    begin=ft.alignment.top_center,
                    end=ft.alignment.bottom_center,
                    colors=["#662E8B57", "#052E8B57"],
                ),
                point=True,
            )
        ],
        border=ft.border.only(
            bottom=ft.BorderSide(1, "#D0D5DD"),
            left=ft.BorderSide(1, "#D0D5DD"),
        ),
        horizontal_grid_lines=ft.ChartGridLines(
            interval=10, color="#ECEEF2", width=1
        ),
        left_axis=ft.ChartAxis(labels_size=28, labels_interval=10),
        bottom_axis=ft.ChartAxis(
            labels=[
                ft.ChartAxisLabel(
                    value=i,
                    label=ft.Container(
                        padding=ft.padding.only(top=6),
                        content=ft.Text(
                            rotulo,
                            size=11,
                            weight=ft.FontWeight.W_600,
                            color=COR_TEXTO,
                        ),
                    ),
                )
                for i, rotulo in enumerate(rotulos_x)
            ],
            labels_size=26,
        ),
        min_y=0,
        max_y=50,
        min_x=0,
        max_x=max(len(rotulos_x) - 1, 1),
        height=205,
        expand=True,
    )

    seletor_periodo = ft.Container(
        bgcolor="white",
        padding=ft.padding.symmetric(horizontal=10, vertical=4),
        border_radius=20,
        content=ft.Row(
            spacing=4,
            controls=[
                ft.Text(
                    "Últimos 6 meses",
                    size=11,
                    weight=ft.FontWeight.W_600,
                    color=COR_TEXTO,
                ),
                ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, size=15, color=COR_TEXTO),
            ],
        ),
    )

    cartao_evolucao = criar_cartao_com_topo_verde(
        titulo="Evolução dos Pacientes",
        icone=ft.Icons.SHOW_CHART_ROUNDED,
        widget_direita=seletor_periodo,
        conteudo_corpo=ft.Container(
            padding=ft.padding.only(left=10, right=20, top=16, bottom=10),
            content=grafico_linha,
        ),
    )

    pacientes = dados.get("pacientes_recentes", [])
    linhas_pacientes = []

    for paciente in pacientes:
        nome = paciente.get("nome", "Paciente")
        ultima_av = paciente.get(
            "ultima_avaliacao", "Sem avaliação registrada"
        )

        linhas_pacientes.append(
            ft.Container(
                padding=ft.padding.symmetric(vertical=10, horizontal=14),
                border=ft.border.only(bottom=ft.BorderSide(1, "#EFECE4")),
                ink=True,
                on_click=lambda e: abrir_aba("pacientes"),
                content=ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            width=36,
                            height=36,
                            border_radius=18,
                            bgcolor=COR_VERDE_MENTA,
                            alignment=ft.alignment.center,
                            content=ft.Icon(
                                ft.Icons.PERSON_ROUNDED,
                                color=COR_VERDE_ESCURO,
                                size=20,
                            ),
                        ),
                        ft.Column(
                            spacing=2,
                            expand=True,
                            controls=[
                                ft.Text(
                                    nome,
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_TEXTO,
                                ),
                                ft.Text(
                                    f"Última avaliação: {ultima_av}",
                                    size=11,
                                    color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                        ft.Container(
                            bgcolor="#CBE6B9",
                            padding=ft.padding.symmetric(horizontal=12, vertical=4),
                            border_radius=14,
                            content=ft.Text(
                                "Ativo",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=COR_VERDE_ESCURO,
                            ),
                        ),
                    ],
                ),
            )
        )

    if not linhas_pacientes:
        linhas_pacientes.append(
            ft.Container(
                padding=24,
                alignment=ft.alignment.center,
                content=ft.Text(
                    "Nenhum paciente cadastrado ainda.",
                    size=13,
                    color=COR_TEXTO_SUAVE,
                ),
            )
        )

    cartao_pacientes = criar_cartao_com_topo_verde(
        titulo="Pacientes Recentes",
        icone=ft.Icons.PEOPLE_ALT_ROUNDED,
        widget_direita=ft.TextButton(
            content=ft.Row(
                spacing=4,
                controls=[
                    ft.Text(
                        "Ver todos",
                        color="white",
                        size=12,
                        weight=ft.FontWeight.W_600,
                    ),
                    ft.Icon(ft.Icons.ARROW_FORWARD, color="white", size=14),
                ],
            ),
            on_click=lambda e: abrir_aba("pacientes"),
        ),
        conteudo_corpo=ft.Column(spacing=0, controls=linhas_pacientes),
    )
    
    acompanhamentos = dados.get("acompanhamentos", [])
    linhas_acomp = []

    estilos_tag = {
        "Avaliação": ("#FBE2B4", "#8A5300"),
        "Consulta": ("#CBE6B9", COR_VERDE_ESCURO),
        "Dieta": ("#FAD1E2", "#9E1450"),
    }

    for acomp in acompanhamentos:
        data_acomp = acomp.get("data", "")
        nome_pac = acomp.get("paciente", "Paciente")
        tipo = acomp.get("tipo", "Consulta")
        bg_tag, cor_tag = estilos_tag.get(
            tipo, (COR_DOURADO_CLARO, COR_TEXTO)
        )

        linhas_acomp.append(
            ft.Container(
                padding=ft.padding.symmetric(vertical=11, horizontal=14),
                border=ft.border.only(bottom=ft.BorderSide(1, "#EFECE4")),
                content=ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.EVENT_NOTE_ROUNDED,
                            color=COR_VERDE_ESCURO,
                            size=20,
                        ),
                        ft.Text(
                            f"{data_acomp} - {nome_pac}",
                            size=12,
                            weight=ft.FontWeight.W_600,
                            color=COR_TEXTO,
                            expand=True,
                        ),
                        ft.Container(
                            width=82,
                            alignment=ft.alignment.center,
                            padding=ft.padding.symmetric(vertical=4),
                            border_radius=14,
                            bgcolor=bg_tag,
                            content=ft.Text(
                                tipo,
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=cor_tag,
                            ),
                        ),
                    ],
                ),
            )
        )

    if not linhas_acomp:
        linhas_acomp.append(
            ft.Container(
                padding=24,
                alignment=ft.alignment.center,
                content=ft.Text(
                    "Nenhum acompanhamento agendado.",
                    size=13,
                    color=COR_TEXTO_SUAVE,
                ),
            )
        )

    cartao_acompanhamentos = criar_cartao_com_topo_verde(
        titulo="Próximos Acompanhamentos",
        icone=ft.Icons.CALENDAR_MONTH_ROUNDED,
        widget_direita=ft.TextButton(
            content=ft.Row(
                spacing=4,
                controls=[
                    ft.Text(
                        "Ver todos",
                        color="white",
                        size=12,
                        weight=ft.FontWeight.W_600,
                    ),
                    ft.Icon(ft.Icons.ARROW_FORWARD, color="white", size=14),
                ],
            ),
            on_click=lambda e: abrir_aba("avaliacoes"),
        ),
        conteudo_corpo=ft.Column(spacing=0, controls=linhas_acomp),
    )

    return ft.Column(
        spacing=16,
        controls=[
            cabecalho,
            indicadores,
            ft.ResponsiveRow(
                spacing=14,
                run_spacing=14,
                controls=[
                    ft.Container(
                        col={"xs": 12},
                        content=cartao_evolucao,
                    ),
                ],
            ),
            ft.ResponsiveRow(
                spacing=14,
                run_spacing=14,
                controls=[
                    ft.Container(
                        col={"xs": 12, "md": 6},
                        content=cartao_pacientes,
                    ),
                    ft.Container(
                        col={"xs": 12, "md": 6},
                        content=cartao_acompanhamentos,
                    ),
                ],
            ),
        ],
    )
