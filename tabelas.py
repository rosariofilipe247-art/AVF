
import flet as ft

from models.tabela import Tabela

from views.componentes import (
    COR_VERDE_ESCURO,
    COR_VERDE_MEDIO,
    COR_VERDE_MENTA,
    COR_DOURADO,
    COR_DOURADO_CLARO,
    COR_ROSA_VIBRANTE,
    COR_FUNDO,
    COR_BRANCO,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
    COR_BORDA,
    COR_ERRO,
    COR_SUCESSO,
    construir_layout_principal,
)


def construir_tela_tabelas(
    page,
    usuario,
    ao_trocar_aba=None,
    ao_sair=None,
):
    usuario = dict(usuario or {})

    resultado = ft.Container(
        visible=False,
        padding=16,
        border_radius=12,
        bgcolor=COR_VERDE_MENTA,
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Text(
                    "",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
                ft.Text(
                    "",
                    size=13,
                    color=COR_TEXTO,
                ),
            ],
        ),
    )

    peso = ft.TextField(
        label="Peso corporal (kg)",
        hint_text="Ex.: 70",
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=10,
        border_color=COR_BORDA,
        focused_border_color=COR_ROSA_VIBRANTE,
    )

    altura = ft.TextField(
        label="Altura (m)",
        hint_text="Ex.: 1,75",
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=10,
        border_color=COR_BORDA,
        focused_border_color=COR_ROSA_VIBRANTE,
    )

    idade = ft.TextField(
        label="Idade (anos)",
        hint_text="Ex.: 25",
        keyboard_type=ft.KeyboardType.NUMBER,
        border_radius=10,
        border_color=COR_BORDA,
    )

    def mostrar_resultado(dados):
        resultado.visible = True

        resultado.content.controls[0].value = (
            f"Seu IMC é {dados['imc']:.2f}"
        )

        resultado.content.controls[1].value = (
            f"Classificação: {dados['classificacao']}"
        )

        resultado.bgcolor = COR_VERDE_MENTA

        if dados["alertas"]:
            resultado.content.controls[1].value += (
                "\n\n" + "\n".join(dados["alertas"])
            )
            resultado.bgcolor = COR_DOURADO_CLARO

        page.update()

    def calcular_imc(e):
        try:
            if not peso.value or not altura.value or not idade.value:
                raise ValueError(
                    "Preencha todos os campos para calcular o IMC."
                )

            idade_informada = int(idade.value.strip())

            dados = Tabela.calcular_imc(
                peso.value,
                altura.value,
                idade_informada,
            )

            mostrar_resultado(dados)

        except Exception as erro:
            resultado.visible = True
            resultado.bgcolor = "#FCE8E8"
            resultado.content.controls[0].value = (
                "Não foi possível calcular"
            )
            resultado.content.controls[1].value = str(erro)
            page.update()

    def limpar_campos(e):
        peso.value = ""
        altura.value = ""
        idade.value = ""
        resultado.visible = False
        page.update()

    botao_calcular = ft.ElevatedButton(
        text="Calcular IMC",
        icon=ft.Icons.CALCULATE_OUTLINED,
        bgcolor=COR_VERDE_ESCURO,
        color=COR_BRANCO,
        height=48,
        on_click=calcular_imc,
    )

    botao_limpar = ft.OutlinedButton(
        text="Limpar",
        icon=ft.Icons.CLEANING_SERVICES_OUTLINED,
        height=48,
        style=ft.ButtonStyle(
            color=COR_VERDE_ESCURO,
        ),
        on_click=limpar_campos,
    )

    cartao_calculadora = ft.Container(
        bgcolor=COR_BRANCO,
        border=ft.border.all(1, COR_BORDA),
        border_radius=14,
        padding=20,
        content=ft.Column(
            spacing=16,
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            padding=10,
                            bgcolor=COR_VERDE_MENTA,
                            border_radius=10,
                            content=ft.Icon(
                                ft.Icons.MONITOR_WEIGHT_OUTLINED,
                                color=COR_VERDE_ESCURO,
                                size=24,
                            ),
                        ),
                        ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text(
                                    "Calculadora de IMC",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Calcule seu índice de massa corporal.",
                                    size=12,
                                    color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    controls=[peso, altura],
                    spacing=12,
                ),
                idade,
                ft.Row(
                    controls=[
                        botao_calcular,
                        botao_limpar,
                    ],
                    wrap=True,
                    spacing=10,
                ),
                resultado,
            ],
        ),
    )

    classificacoes = Tabela.listar_classificacoes_imc()

    linhas = []

    for faixa in classificacoes:
        minimo = faixa["minimo"]
        maximo = faixa["maximo"]

        if maximo is None:
            intervalo = f"{minimo:.1f} ou mais"
        else:
            intervalo = f"{minimo:.1f} a menos de {maximo:.1f}"

        linhas.append(
            ft.DataRow(
                cells=[
                    ft.DataCell(
                        ft.Text(
                            intervalo,
                            color=COR_TEXTO,
                            size=13,
                        )
                    ),
                    ft.DataCell(
                        ft.Text(
                            faixa["classificacao"],
                            color=COR_VERDE_ESCURO,
                            weight=ft.FontWeight.W_500,
                            size=13,
                        )
                    ),
                ]
            )
        )

    tabela_referencia = ft.DataTable(
        columns=[
            ft.DataColumn(
                ft.Text(
                    "IMC",
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                )
            ),
            ft.DataColumn(
                ft.Text(
                    "Classificação",
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                )
            ),
        ],
        rows=linhas,
        column_spacing=24,
        horizontal_margin=12,
        heading_row_height=48,
        data_row_min_height=48,
        border=ft.border.all(1, COR_BORDA),
        border_radius=10,
        heading_row_color=COR_VERDE_MENTA,
    )

    cartao_referencia = ft.Container(
        bgcolor=COR_BRANCO,
        border=ft.border.all(1, COR_BORDA),
        border_radius=14,
        padding=20,
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            padding=10,
                            bgcolor=COR_DOURADO_CLARO,
                            border_radius=10,
                            content=ft.Icon(
                                ft.Icons.TABLE_CHART_OUTLINED,
                                color=COR_DOURADO,
                                size=24,
                            ),
                        ),
                        ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text(
                                    "Tabela de referência",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Classificação do IMC para adultos.",
                                    size=12,
                                    color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    controls=[tabela_referencia],
                    scroll=ft.ScrollMode.AUTO,
                ),
            ],
        ),
    )

    aviso = ft.Container(
        bgcolor=COR_DOURADO_CLARO,
        border_radius=10,
        padding=14,
        content=ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Icon(
                    ft.Icons.INFO_OUTLINE,
                    color=COR_DOURADO,
                    size=21,
                ),
                ft.Container(
                    content=ft.Text(
                        "O IMC é um indicador de triagem e não "
                        "substitui uma avaliação nutricional completa. "
                        "Esta tabela utiliza referências para adultos "
                        "a partir de 18 anos.",
                        size=12,
                        color=COR_TEXTO,
                    ),
                    expand=True,
                ),
            ],
        ),
    )

    cabecalho = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Column(
                spacing=4,
                controls=[
                    ft.Text(
                        "Tabelas e referências",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=COR_VERDE_ESCURO,
                    ),
                    ft.Text(
                        "Consulte as referências nutricionais.",
                        size=13,
                        color=COR_TEXTO_SUAVE,
                    ),
                ],
            ),
            ft.ElevatedButton(
                text="Voltar",
                icon=ft.Icons.ARROW_BACK_ROUNDED,
                bgcolor=COR_VERDE_ESCURO,
                color=COR_BRANCO,
                on_click=lambda e: (
                    ao_trocar_aba("area_paciente")
                    if ao_trocar_aba else None
                ),
            ),
        ],
        wrap=True,
    )

    conteudo = ft.Container(
        expand=True,
        bgcolor=COR_FUNDO,
        padding=20,
        content=ft.Column(
            spacing=18,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                cabecalho,
                cartao_calculadora,
                cartao_referencia,
                aviso,
            ],
        ),
    )

    return construir_layout_principal(
        page=page,
        usuario=usuario,
        aba_ativa="tabelas",
        conteudo_principal=conteudo,
        ao_trocar_aba=ao_trocar_aba,
        ao_sair=ao_sair,
    )
