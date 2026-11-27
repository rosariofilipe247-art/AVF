from __future__ import annotations

import flet as ft

from database import conectar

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
    mostrar_aviso,
    criar_cartao,
)


def _buscar_dados_paciente(usuario_id: int) -> dict:
    """Busca os dados básicos do paciente ligado ao usuário autenticado."""
    conn = conectar()
    try:
        paciente = conn.execute(
            """
            SELECT id, nome, email
            FROM pacientes
            WHERE usuario_id = ? AND ativo = 1
            LIMIT 1
            """,
            (usuario_id,),
        ).fetchone()

        if not paciente:
            return {
                "paciente_id": None,
                "nome": "Paciente",
                "dietas_publicadas": 0,
                "mensagens_nao_lidas": 0,
            }

        paciente_id = paciente["id"]

        # Conta apenas versões publicadas das dietas vinculadas ao paciente.
        dietas = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM dietas AS d
            INNER JOIN dietas_versoes AS dv
                ON dv.dieta_id = d.id
            WHERE d.paciente_id = ?
              AND UPPER(dv.estado) = 'PUBLICADA'
            """,
            (paciente_id,),
        ).fetchone()

        # A conversa é localizada pelo vínculo entre paciente e usuário.
        mensagens = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM mensagens AS m
            INNER JOIN conversas AS c
                ON c.id = m.conversa_id
            WHERE c.paciente_id = ?
              AND c.ativa = 1
              AND m.lida = 0
              AND m.remetente_id != ?
            """,
            (paciente_id, usuario_id),
        ).fetchone()

        return {
            "paciente_id": paciente_id,
            "nome": paciente["nome"] or "Paciente",
            "dietas_publicadas": int(dietas["total"] or 0),
            "mensagens_nao_lidas": int(mensagens["total"] or 0),
        }
    finally:
        conn.close()


def _cartao_indicador(titulo: str, valor: str, icone, cor: str):
    return criar_cartao(
        ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icone, color=cor, size=25),
                    bgcolor=COR_FUNDO,
                    border_radius=13,
                    padding=12,
                ),
                ft.Column(
                    [
                        ft.Text(
                            titulo,
                            size=11,
                            color=COR_TEXTO_SUAVE,
                            max_lines=2,
                        ),
                        ft.Text(
                            valor,
                            size=23,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=15,
        expand=True,
    )


def _cartao_atalho(
    titulo: str,
    descricao: str,
    icone,
    aba: str,
    ao_trocar_aba,
    cor: str = COR_VERDE_MEDIO,
):
    return ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Icon(icone, color=cor, size=24),
                    bgcolor=COR_FUNDO,
                    border_radius=12,
                    padding=12,
                ),
                ft.Column(
                    [
                        ft.Text(
                            titulo,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            descricao,
                            size=11,
                            color=COR_TEXTO_SUAVE,
                            max_lines=2,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
                ft.Icon(
                    ft.Icons.ARROW_FORWARD_IOS_ROUNDED,
                    size=15,
                    color=COR_TEXTO_SUAVE,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=COR_BRANCO,
        border=ft.border.all(1, COR_BORDA),
        border_radius=15,
        padding=14,
        ink=True,
        on_click=(
            (lambda e, destino=aba: ao_trocar_aba(destino))
            if callable(ao_trocar_aba)
            else None
        ),
    )


def construir_area_paciente(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
    ao_sair=None,
):
    """
    Monta o painel inicial do paciente.

    O paciente pode consultar os módulos liberados pela nutricionista.
    A tela não permite alterar avaliações, medidas ou dietas.
    """
    perfil = str(usuario.get("perfil", "")).strip().upper()
    if perfil != "PACIENTE":
        mostrar_aviso(
            page,
            "Esta área está disponível somente para contas de paciente.",
            "erro",
        )
        return ft.Container()

    try:
        dados = _buscar_dados_paciente(int(usuario["id"]))
    except Exception as erro:
        mostrar_aviso(
            page,
            f"Não foi possível carregar seus dados: {erro}",
            "erro",
        )
        dados = {
            "paciente_id": None,
            "nome": usuario.get("nome", "Paciente"),
            "dietas_publicadas": 0,
            "mensagens_nao_lidas": 0,
        }

    nome = dados["nome"]
    primeiro_nome = nome.strip().split(" ")[0] if nome.strip() else "Paciente"

    cabecalho = ft.Container(
        content=ft.Row(
            [
                ft.Container(
                    content=ft.Icon(
                        ft.Icons.PERSON_ROUNDED,
                        color=COR_BRANCO,
                        size=30,
                    ),
                    bgcolor=COR_VERDE_ESCURO,
                    border_radius=16,
                    padding=13,
                ),
                ft.Column(
                    [
                        ft.Text(
                            f"Olá, {primeiro_nome}!",
                            size=23,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            "Acompanhe aqui suas informações e seu progresso.",
                            size=12,
                            color=COR_TEXTO_SUAVE,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(bottom=5),
    )

    indicadores = ft.ResponsiveRow(
        [
            ft.Container(
                content=_cartao_indicador(
                    "Dietas publicadas",
                    str(dados["dietas_publicadas"]),
                    ft.Icons.RESTAURANT_MENU_ROUNDED,
                    COR_VERDE_MEDIO,
                ),
                col={"xs": 12, "sm": 6, "md": 4},
            ),
            ft.Container(
                content=_cartao_indicador(
                    "Mensagens não lidas",
                    str(dados["mensagens_nao_lidas"]),
                    ft.Icons.MARK_CHAT_UNREAD_OUTLINED,
                    COR_ROSA_VIBRANTE,
                ),
                col={"xs": 12, "sm": 6, "md": 4},
            ),
            ft.Container(
                content=_cartao_indicador(
                    "Seu acompanhamento",
                    "Ativo" if dados["paciente_id"] else "Pendente",
                    ft.Icons.FAVORITE_ROUNDED,
                    COR_DOURADO,
                ),
                col={"xs": 12, "sm": 12, "md": 4},
            ),
        ],
        spacing=12,
        run_spacing=12,
    )

    titulo_atalhos = ft.Column(
        [
            ft.Text(
                "Meu acompanhamento",
                size=18,
                weight=ft.FontWeight.BOLD,
                color=COR_VERDE_ESCURO,
            ),
            ft.Text(
                "Acesse as informações disponibilizadas pela nutricionista.",
                size=12,
                color=COR_TEXTO_SUAVE,
            ),
        ],
        spacing=4,
    )

    atalhos = ft.ResponsiveRow(
        [
            ft.Container(
                content=_cartao_atalho(
                    "Minhas avaliações",
                    "Consulte avaliações e resultados publicados.",
                    ft.Icons.ASSIGNMENT_OUTLINED,
                    "avaliacoes",
                    ao_trocar_aba,
                ),
                col={"xs": 12, "md": 6},
            ),
            ft.Container(
                content=_cartao_atalho(
                    "Minha evolução",
                    "Acompanhe os gráficos e indicadores liberados.",
                    ft.Icons.SHOW_CHART_ROUNDED,
                    "graficos",
                    ao_trocar_aba,
                ),
                col={"xs": 12, "md": 6},
            ),
            ft.Container(
                content=_cartao_atalho(
                    "Minhas dietas",
                    "Visualize seu plano alimentar e orientações.",
                    ft.Icons.RESTAURANT_MENU_ROUNDED,
                    "dietas",
                    ao_trocar_aba,
                ),
                col={"xs": 12, "md": 6},
            ),
            ft.Container(
                content=_cartao_atalho(
                    "Meus arquivos",
                    "Acesse documentos e materiais compartilhados.",
                    ft.Icons.FOLDER_OPEN_ROUNDED,
                    "arquivos",
                    ao_trocar_aba,
                ),
                col={"xs": 12, "md": 6},
            ),
            ft.Container(
                content=_cartao_atalho(
                    "Minhas tabelas",
                    "Consulte tabelas e registros disponibilizados.",
                    ft.Icons.TABLE_CHART_OUTLINED,
                    "tabelas",
                    ao_trocar_aba,
                ),
                col={"xs": 12, "md": 6},
            ),
            ft.Container(
                content=_cartao_atalho(
                    "Mensagens",
                    "Converse diretamente com sua nutricionista.",
                    ft.Icons.CHAT_BUBBLE_OUTLINE_ROUNDED,
                    "mensagens",
                    ao_trocar_aba,
                    COR_ROSA_VIBRANTE,
                ),
                col={"xs": 12, "md": 6},
            ),
        ],
        spacing=12,
        run_spacing=12,
    )

    aviso_privacidade = criar_cartao(
        ft.Row(
            [
                ft.Icon(
                    ft.Icons.LOCK_OUTLINE_ROUNDED,
                    color=COR_VERDE_MEDIO,
                    size=22,
                ),
                ft.Column(
                    [
                        ft.Text(
                            "Seus dados são pessoais",
                            size=13,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            "Você visualiza somente as informações liberadas "
                            "pela sua nutricionista. Resultados clínicos não "
                            "podem ser alterados nesta área.",
                            size=11,
                            color=COR_TEXTO_SUAVE,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        padding=15,
    )

    conteudo = ft.Column(
        [
            cabecalho,
            indicadores,
            titulo_atalhos,
            atalhos,
            aviso_privacidade,
        ],
        spacing=18,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return conteudo

