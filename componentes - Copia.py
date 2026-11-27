
import flet as ft


COR_VERDE_ESCURO = "#173F35"
COR_VERDE_MEDIO = "#2D6A55"
COR_VERDE_MENTA = "#E8F1EB"

COR_DOURADO = "#C9A45C"
COR_DOURADO_CLARO = "#F7F0DF"

COR_ROSA_VIBRANTE = "#D98291"
COR_ROSA_CLARO = "#F8E8EA"

COR_FUNDO = "#F7F5EF"
COR_BRANCO = "#FFFFFF"

COR_TEXTO = "#26352F"
COR_TEXTO_SUAVE = "#718078"
COR_BORDA = "#E5E2D8"

COR_ERRO = "#B94A48"
COR_SUCESSO = "#34785A"



def mostrar_aviso(page: ft.Page, texto: str, tipo: str = "sucesso"):

    cores = {
        "sucesso": COR_SUCESSO,
        "erro": COR_ERRO,
        "info": COR_VERDE_ESCURO,
    }

    page.snack_bar = ft.SnackBar(
        content=ft.Text(
            texto,
            color="white",
            weight=ft.FontWeight.W_500,
        ),
        bgcolor=cores.get(tipo, COR_VERDE_ESCURO),
        duration=3500,
    )

    page.snack_bar.open = True
    page.update()


# =========================================================
# CARTÕES
# =========================================================

def criar_cartao(conteudo, padding=20, expand=False):

    return ft.Container(
        padding=padding,
        bgcolor=COR_BRANCO,
        border_radius=14,
        border=ft.border.all(1, "#E5E0D5"),
        expand=expand,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color="#0D000000",
            offset=ft.Offset(0, 3),
        ),
        content=conteudo,
    )


def criar_cartao_resumo(titulo: str, valor: str, icone):

    return criar_cartao(
        padding=16,
        expand=True,
        conteudo=ft.Row(
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=48,
                    height=48,
                    border_radius=12,
                    bgcolor=COR_DOURADO,
                    alignment=ft.alignment.center,
                    content=ft.Icon(
                        icone,
                        color="white",
                        size=24,
                    ),
                ),
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text(
                            str(valor),
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=COR_TEXTO,
                        ),
                        ft.Text(
                            titulo,
                            size=12,
                            color=COR_TEXTO_SUAVE,
                            weight=ft.FontWeight.W_500,
                        ),
                    ],
                ),
            ],
        ),
    )
def criar_botao_primario(texto: str, ao_clicar, icone=None, largura=None):

    return ft.ElevatedButton(
        text=texto,
        icon=icone,
        bgcolor=COR_VERDE_ESCURO,
        color="white",
        height=44,
        width=largura,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
        on_click=ao_clicar,
    )


def criar_botao_destaque(texto: str, ao_clicar, icone=None, largura=None):

    return ft.ElevatedButton(
        text=texto,
        icon=icone,
        bgcolor=COR_ROSA_VIBRANTE,
        color="white",
        height=44,
        width=largura,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
        ),
        on_click=ao_clicar,
    )




def criar_campo_texto(
    rotulo: str,
    dica: str = "",
    icone=None,
    senha: bool = False,
    multilinha: bool = False,
    valor_inicial: str = "",
    expand=False,
):

    return ft.TextField(
        label=rotulo,
        hint_text=dica,
        value=valor_inicial,
        prefix_icon=icone,
        password=senha,
        can_reveal_password=senha,
        multiline=multilinha,
        min_lines=3 if multilinha else 1,
        max_lines=6 if multilinha else 1,
        border_color=COR_VERDE_ESCURO,
        focused_border_color=COR_ROSA_VIBRANTE,
        border_radius=10,
        expand=expand,
    )
def construir_layout_principal(
    page: ft.Page,
    usuario: dict,
    aba_ativa: str,
    conteudo_principal: ft.Control,
    ao_trocar_aba,
    ao_sair,
    nao_lidas: int = 0,
):

    perfil = str(usuario.get("perfil", "")).strip().lower()
    eh_nutri = perfil == "nutricionista"

    if eh_nutri:
        itens_menu = [
            ("dashboard", "Início"),
            ("pacientes", "Pacientes"),
            ("avaliacoes", "Avaliações"),
            ("dietas", "Dietas"),
            ("graficos", "Evolução"),
            ("mensagens", "Mensagens"),
        ]
    else:
        itens_menu = [
            ("area_paciente", "Meu Painel"),
            ("graficos", "Minha Evolução"),
            ("mensagens", "Mensagens"),
        ]

    botoes_navegacao = []

    for chave, titulo in itens_menu:

        selecionado = chave == aba_ativa

        controles_aba = [
            ft.Text(
                titulo,
                size=13,
                weight=(
                    ft.FontWeight.BOLD
                    if selecionado
                    else ft.FontWeight.W_500
                ),
                color=COR_BRANCO if selecionado else COR_TEXTO,
            )
        ]

        if chave == "mensagens" and nao_lidas > 0:
            controles_aba.append(
                ft.Container(
                    padding=ft.padding.symmetric(
                        horizontal=7,
                        vertical=2,
                    ),
                    border_radius=12,
                    bgcolor=COR_ROSA_VIBRANTE,
                    content=ft.Text(
                        str(nao_lidas),
                        size=11,
                        color=COR_BRANCO,
                        weight=ft.FontWeight.BOLD,
                    ),
                )
            )

        botoes_navegacao.append(
            ft.Container(
                padding=ft.padding.symmetric(
                    horizontal=16,
                    vertical=8,
                ),
                border_radius=20,
                bgcolor=(
                    COR_VERDE_ESCURO
                    if selecionado
                    else "transparent"
                ),
                ink=True,
                on_click=lambda e, dest=chave: ao_trocar_aba(dest),
                content=ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=controles_aba,
                ),
            )
        )

    # BARRA SUPERIOR

    barra_superior = ft.Container(
        bgcolor=COR_VERDE_ESCURO,
        padding=ft.padding.symmetric(
            horizontal=22,
            vertical=14,
        ),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(
                    "Avaliação Nutricional e Física",
                    color=COR_BRANCO,
                    size=21,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Text(
                            usuario.get("nome", "Usuário"),
                            color=COR_BRANCO,
                            size=13,
                            weight=ft.FontWeight.W_500,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.LOGOUT_ROUNDED,
                            icon_color=COR_BRANCO,
                            bgcolor=COR_ROSA_VIBRANTE,
                            tooltip="Sair do sistema",
                            on_click=ao_sair,
                        ),
                    ],
                ),
            ],
        ),
    )

    # MENU HORIZONTAL

    barra_menu_horizontal = ft.Container(
        bgcolor=COR_BRANCO,
        padding=ft.padding.symmetric(
            horizontal=16,
            vertical=10,
        ),
        border=ft.border.only(
            bottom=ft.BorderSide(1, "#E5E0D5"),
        ),
        content=ft.Row(
            scroll=ft.ScrollMode.AUTO,
            spacing=8,
            controls=botoes_navegacao,
        ),
    )

    # ÁREA DE CONTEÚDO

    area_conteudo = ft.Container(
        expand=True,
        bgcolor=COR_FUNDO,
        padding=22,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[
                conteudo_principal,
            ],
        ),
    )

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            barra_superior,
            barra_menu_horizontal,
            area_conteudo,
        ],
    )
