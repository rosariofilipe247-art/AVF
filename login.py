import flet as ft

from services.auth import Auth
from services.seguranca import Seguranca
from models.usuario import Usuario
from views.componentes import (
    COR_VERDE_ESCURO,
    COR_VERDE_MEDIO,
    COR_VERDE_MENTA,
    COR_DOURADO,
    COR_DOURADO_CLARO,
    COR_ROSA_VIBRANTE,
    COR_ROSA_CLARO,
    COR_FUNDO,
    COR_BRANCO,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
    COR_BORDA,
    COR_ERRO,
    COR_SUCESSO,
    mostrar_aviso,
)


def construir_tela_login(page: ft.Page, ao_logar):
    # -------------------- CAMPOS DE LOGIN --------------------
    campo_email = ft.TextField(
        hint_text="E-mail",
        prefix_icon=ft.Icons.EMAIL,
        keyboard_type=ft.KeyboardType.EMAIL,
        focus_color="#8FA399",
        focused_border_color=COR_VERDE_ESCURO,
        border_radius=12,
        bgcolor="#F7F5EE",
        cursor_color=COR_VERDE_ESCURO,
        text_size=15,
        height=54,
        content_padding=ft.padding.symmetric(horizontal=16, vertical=14),
    )

    campo_senha = ft.TextField(
        hint_text="Senha",
        prefix_icon=ft.Icons.LOCK,
        password=True,
        can_reveal_password=True,
        border_color="#8FA399",
        focused_border_color=COR_VERDE_ESCURO,
        border_radius=12,
        bgcolor="#F7F5EE",
        cursor_color=COR_VERDE_ESCURO,
        text_size=15,
        height=54,
        content_padding=ft.padding.symmetric(horizontal=16, vertical=14),
    )

    texto_botao = ft.Text("Entrar", size=18, weight=ft.FontWeight.BOLD)

    # -------------------- CAMPOS DE CADASTRO --------------------
    campo_nome_cadastro = ft.TextField(
        label="Nome completo",
        prefix_icon=ft.Icons.PERSON,
        border_radius=12,
        bgcolor="#F7F5EE",
        focused_border_color=COR_VERDE_ESCURO,
        text_size=15,
    )
    campo_email_cadastro = ft.TextField(
        label="E-mail",
        prefix_icon=ft.Icons.EMAIL,
        keyboard_type=ft.KeyboardType.EMAIL,
        border_radius=12,
        bgcolor="#F7F5EE",
        focused_border_color=COR_VERDE_ESCURO,
        text_size=15,
    )
    campo_senha_cadastro = ft.TextField(
        label="Senha",
        prefix_icon=ft.Icons.LOCK,
        password=True,
        can_reveal_password=True,
        border_radius=12,
        bgcolor="#F7F5EE",
        focused_border_color=COR_VERDE_ESCURO,
        text_size=15,
    )
    campo_confirmar_senha = ft.TextField(
        label="Confirmar senha",
        prefix_icon=ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
        border_radius=12,
        bgcolor="#F7F5EE",
        focused_border_color=COR_VERDE_ESCURO,
        text_size=15,
    )

    def realizar_login(e=None):
        email = campo_email.value.strip() if campo_email.value else ""
        senha = campo_senha.value if campo_senha.value else ""

        if not email or not senha:
            mostrar_aviso(page, "Informe seu e-mail e sua senha.", "erro")
            return

        botao_entrar.disabled = True
        texto_botao.value = "Entrando..."
        page.update()

        try:
            resultado = Auth.login(email, senha)
            ao_logar(resultado)
        except (ValueError, PermissionError) as erro:
            mostrar_aviso(page, str(erro), "erro")
        except Exception as erro:
            print(f"Erro no login: {erro}")
            mostrar_aviso(
                page,
                "Não foi possível realizar o login. Verifique os dados e tente novamente.",
                "erro",
            )
        finally:
            botao_entrar.disabled = False
            texto_botao.value = "Entrar"
            page.update()

    campo_senha.on_submit = realizar_login

    def realizar_cadastro(e=None):
        nome = campo_nome_cadastro.value.strip() if campo_nome_cadastro.value else ""
        email = campo_email_cadastro.value.strip() if campo_email_cadastro.value else ""
        senha = campo_senha_cadastro.value if campo_senha_cadastro.value else ""
        confirmar = campo_confirmar_senha.value if campo_confirmar_senha.value else ""

        if not nome or not email or not senha or not confirmar:
            mostrar_aviso(page, "Preencha todos os campos do cadastro.", "erro")
            return

        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            mostrar_aviso(page, "Informe um endereço de e-mail válido.", "erro")
            return

        if len(senha) < 8:
            mostrar_aviso(page, "A senha deve ter pelo menos 8 caracteres.", "erro")
            return

        if senha != confirmar:
            mostrar_aviso(page, "As senhas não são iguais.", "erro")
            return

        botao_cadastrar.disabled = True
        texto_botao_cadastrar.value = "Criando conta..."
        page.update()

        try:
            senha_hash = Seguranca.gerar_hash_senha(senha)
            Usuario.cadastrar(
                nome=nome,
                email=email,
                senha_hash=senha_hash,
                perfil="nutricionista",
            )

            campo_email.value = email
            campo_senha.value = ""
            campo_nome_cadastro.value = ""
            campo_email_cadastro.value = ""
            campo_senha_cadastro.value = ""
            campo_confirmar_senha.value = ""

            mostrar_tela_login()
            mostrar_aviso(
                page,
                "Conta de nutricionista criada com sucesso! Agora entre com seu e-mail e senha.",
                "sucesso",
            )
        except (ValueError, PermissionError) as erro:
            mostrar_aviso(page, str(erro), "erro")
        except Exception as erro:
            print(f"Erro ao cadastrar nutricionista: {erro}")
            mostrar_aviso(
                page,
                "Não foi possível criar a conta. Confira os dados e tente novamente.",
                "erro",
            )
        finally:
            botao_cadastrar.disabled = False
            texto_botao_cadastrar.value = "Criar conta"
            page.update()

    def recuperar_senha(e=None):
        mostrar_aviso(
            page,
            "A recuperação de senha será disponibilizada em breve.",
            "info",
        )

    # -------------------- ELEMENTOS VISUAIS --------------------
    bloco_titulo = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=6,
        controls=[
            ft.Image(
                src="logo.png",
                width=125,
                height=125,
                fit=ft.ImageFit.CONTAIN,
            ),
            ft.Text(
                "Avaliação\nNutricional e Física",
                size=30,
                weight=ft.FontWeight.BOLD,
                color=COR_VERDE_ESCURO,
                text_align=ft.TextAlign.CENTER,
                height=72,
            ),
            ft.Container(
                width=220,
                height=3,
                gradient=ft.LinearGradient(
                    colors=["transparent", COR_DOURADO, "transparent"],
                ),
                border_radius=10,
            ),
            ft.Text(
                "Cuide do seu corpo,\nconquiste uma vida mais saudável!",
                size=16,
                italic=True,
                color=COR_VERDE_ESCURO,
                text_align=ft.TextAlign.CENTER,
            ),
        ],
    )

    def criar_item_beneficio_desktop(icone, texto):
        return ft.Row(
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=42,
                    height=42,
                    border_radius=21,
                    bgcolor=COR_VERDE_ESCURO,
                    border=ft.border.all(1.5, COR_DOURADO),
                    alignment=ft.alignment.center,
                    content=ft.Icon(icone, color="white", size=20),
                ),
                ft.Text(
                    texto,
                    size=15,
                    weight=ft.FontWeight.W_500,
                    color=COR_TEXTO,
                ),
            ],
        )

    beneficios_desktop = ft.Container(
        padding=ft.padding.only(left=110, top=15),
        content=ft.Column(
            spacing=12,
            controls=[
                criar_item_beneficio_desktop(
                    ft.Icons.INSERT_CHART, "Avaliação completa"
                ),
                criar_item_beneficio_desktop(
                    ft.Icons.ECO, "Acompanhamento\npersonalizado"
                ),
                criar_item_beneficio_desktop(
                    ft.Icons.FAVORITE, "Saúde e bem-estar"
                ),
            ],
        ),
    )

    def criar_item_beneficio_mobile(icone, texto):
        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            expand=True,
            controls=[
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=18,
                    bgcolor=COR_VERDE_ESCURO,
                    alignment=ft.alignment.center,
                    content=ft.Icon(icone, color="white", size=18),
                ),
                ft.Text(
                    texto,
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=COR_TEXTO,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        )

    beneficios_mobile = ft.Container(
        padding=ft.padding.only(top=12, bottom=70),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                criar_item_beneficio_mobile(
                    ft.Icons.INSERT_CHART, "Avaliação\nCompleta"
                ),
                ft.Container(width=1, height=55, bgcolor="#B0B8B4"),
                criar_item_beneficio_mobile(
                    ft.Icons.ECO, "Acompanhamento\nPersonalizado"
                ),
                ft.Container(width=1, height=55, bgcolor="#B0B8B4"),
                criar_item_beneficio_mobile(
                    ft.Icons.FAVORITE, "Saúde e\nBem-estar"
                ),
            ],
        ),
    )

    cabecalho_login = ft.Container(
        bgcolor=COR_VERDE_ESCURO,
        width=float("inf"),
        padding=ft.padding.symmetric(vertical=20, horizontal=16),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Container(
                    width=56,
                    height=56,
                    border_radius=28,
                    border=ft.border.all(2, COR_DOURADO),
                    alignment=ft.alignment.center,
                    content=ft.Icon(
                        ft.Icons.LOCK,
                        color=COR_DOURADO_CLARO,
                        size=28,
                    ),
                ),
                ft.Text(
                    "Acesso ao Sistema",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color="white",
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Entre com suas credenciais para continuar",
                    size=13,
                    color="#E8ECEA",
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
    )

    cabecalho_cadastro = ft.Container(
        bgcolor=COR_VERDE_ESCURO,
        width=float("inf"),
        padding=ft.padding.symmetric(vertical=20, horizontal=16),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Container(
                    width=56,
                    height=56,
                    border_radius=28,
                    border=ft.border.all(2, COR_DOURADO),
                    alignment=ft.alignment.center,
                    content=ft.Icon(
                        ft.Icons.PERSON_ADD_ALT_1,
                        color=COR_DOURADO_CLARO,
                        size=28,
                    ),
                ),
                ft.Text(
                    "Criar conta de nutricionista",
                    size=21,
                    weight=ft.FontWeight.BOLD,
                    color="white",
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Preencha os dados para começar",
                    size=13,
                    color="#E8ECEA",
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
    )

    botao_entrar = ft.ElevatedButton(
        height=52,
        width=float("inf"),
        bgcolor=COR_VERDE_ESCURO,
        color="white",
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=14),
            elevation=2,
        ),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Icon(ft.Icons.LOGIN_ROUNDED, color="white", size=24),
                texto_botao,
            ],
        ),
        on_click=realizar_login,
    )

    texto_botao_cadastrar = ft.Text(
        "Criar conta",
        size=17,
        weight=ft.FontWeight.BOLD,
    )
    botao_cadastrar = ft.ElevatedButton(
        height=50,
        width=float("inf"),
        bgcolor=COR_VERDE_ESCURO,
        color="white",
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=14),
            elevation=2,
        ),
        content=texto_botao_cadastrar,
        on_click=realizar_cadastro,
    )

    link_recuperar = ft.Container(
        on_click=recuperar_senha,
        padding=ft.padding.symmetric(vertical=4),
        content=ft.Text(
            "Esqueci minha senha?",
            size=14,
            weight=ft.FontWeight.W_600,
            color=COR_ROSA_VIBRANTE,
            style=ft.TextStyle(
                decoration=ft.TextDecoration.UNDERLINE,
            ),
        ),
    )

    def mostrar_tela_login(e=None):
        cabecalho_cartao.content = cabecalho_login
        area_formulario.content = ft.Column(
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                campo_email,
                campo_senha,
                ft.Row(
                    alignment=ft.MainAxisAlignment.END,
                    controls=[link_recuperar],
                ),
                botao_entrar,
                ft.TextButton(
                    "Criar conta",
                    icon=ft.Icons.PERSON_ADD_ALT_1,
                    on_click=mostrar_tela_cadastro,
                ),
                ft.Container(height=2),
                aviso_seguranca,
            ],
        )
        page.update()

    def mostrar_tela_cadastro(e=None):
        cabecalho_cartao.content = cabecalho_cadastro
        area_formulario.content = ft.Column(
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                campo_nome_cadastro,
                campo_email_cadastro,
                campo_senha_cadastro,
                campo_confirmar_senha,
                botao_cadastrar,
                ft.TextButton(
                    "Voltar para o login",
                    icon=ft.Icons.ARROW_BACK,
                    on_click=mostrar_tela_login,
                ),
            ],
        )
        page.update()

    aviso_seguranca = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=12,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=12,
                controls=[
                    ft.Container(expand=True, height=1, bgcolor="#C4C9C7"),
                    ft.Text(
                        "Acesso protegido",
                        size=13,
                        color=COR_TEXTO_SUAVE,
                    ),
                    ft.Container(expand=True, height=1, bgcolor="#C4C9C7"),
                ],
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(
                        ft.Icons.VERIFIED_USER,
                        color=COR_VERDE_ESCURO,
                        size=20,
                    ),
                    ft.Text(
                        "Seus dados estão protegidos",
                        size=13,
                        weight=ft.FontWeight.W_500,
                        color=COR_TEXTO,
                    ),
                ],
            ),
        ],
    )

    cabecalho_cartao = ft.Container(content=cabecalho_login)
    area_formulario = ft.Container(
        padding=ft.padding.symmetric(horizontal=22, vertical=20),
    )

    cartao_login = ft.Container(
        bgcolor="#FAF7F0",
        border=ft.border.all(2, COR_DOURADO),
        border_radius=22,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=20,
            color="#22000000",
            offset=ft.Offset(0, 6),
        ),
        content=ft.Column(
            spacing=0,
            controls=[
                cabecalho_cartao,
                area_formulario,
            ],
        ),
    )

    # Inicializa o conteúdo da tela de login.
    mostrar_tela_login()

    imagem_fundo = ft.Image(
        src="fundo_desktop.png",
        fit=ft.ImageFit.COVER,
        expand=True,
    )
    container_conteudo = ft.Container(expand=True)

    def atualizar_layout(e=None):
        largura = page.width or 1000
        eh_mobile = largura < 800

        if eh_mobile:
            imagem_fundo.src = "fundo_mobile.png"
            container_conteudo.content = ft.Column(
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Container(height=10),
                    bloco_titulo,
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=18),
                        content=cartao_login,
                    ),
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=14),
                        content=beneficios_mobile,
                    ),
                ],
            )
        else:
            imagem_fundo.src = "fundo_desktop.png"
            container_conteudo.content = ft.Container(
                alignment=ft.alignment.center,
                padding=ft.padding.symmetric(
                    horizontal=40,
                    vertical=20,
                ),
                content=ft.Row(
                    width=1120,
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            expand=5,
                            padding=ft.padding.only(bottom=60),
                            content=ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=10,
                                controls=[
                                    bloco_titulo,
                                    beneficios_desktop,
                                ],
                            ),
                        ),
                        ft.Container(
                            expand=5,
                            padding=ft.padding.symmetric(horizontal=20),
                            content=cartao_login,
                        ),
                    ],
                ),
            )

        page.update()

    page.on_resized = atualizar_layout
    atualizar_layout()

    return ft.Stack(
        expand=True,
        controls=[
            ft.Container(
                expand=True,
                bgcolor=COR_FUNDO,
                content=imagem_fundo,
            ),
            container_conteudo,
        ],
    )


# Mantém compatibilidade caso algum arquivo antigo use o nome com erro.
construir_tala_login = construir_tela_login

