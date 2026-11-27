
import flet as ft

from models.dieta import Dieta
from views.componentes import (
    COR_VERDE_ESCURO,
    COR_VERDE_MEDIO,
    COR_VERDE_MENTA,
    COR_ROSA_VIBRANTE,
    COR_DOURADO,
    COR_BRANCO,
    COR_FUNDO,
    COR_TEXTO,
    COR_TEXTO_SUAVE,
    COR_BORDA,
    criar_cartao,
    mostrar_aviso,
)


def construir_tela_dieta_paciente(page: ft.Page, usuario: dict):
    usuario_id = usuario.get("id")

    if not usuario_id:
        raise ValueError("Não foi possível identificar o paciente.")

    conteudo_dieta = ft.Column(spacing=14)

    def texto(valor, padrao="Não informado"):
        return str(valor) if valor not in (None, "") else padrao

    def carregar_dieta(versao_id):
        try:
            dados = Dieta.buscar_versao_completa(versao_id)

            if not dados:
                mostrar_aviso(
                    page,
                    "Não foi possível localizar esta dieta.",
                    "erro",
                )
                return

            conteudo_dieta.controls.clear()

            conteudo_dieta.controls.append(
                ft.Text(
                    texto(dados.get("titulo"), "Minha dieta"),
                    size=21,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                )
            )

            conteudo_dieta.controls.append(
                ft.Text(
                    f"Versão {texto(dados.get('numero_versao'))}",
                    size=12,
                    color=COR_TEXTO_SUAVE,
                )
            )

            orientacoes = dados.get("orientacoes_gerais")

            if orientacoes:
                conteudo_dieta.controls.append(
                    criar_cartao(
                        conteudo=ft.Column(
                            [
                                ft.Text(
                                    "Orientações gerais",
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    str(orientacoes),
                                    color=COR_TEXTO,
                                    selectable=True,
                                ),
                            ],
                            spacing=8,
                        ),
                        padding=16,
                    )
                )

            for refeicao in dados.get("refeicoes", []):
                alimentos = []

                for alimento in refeicao.get("alimentos", []):
                    quantidade = texto(alimento.get("quantidade"), "")
                    unidade = texto(alimento.get("unidade"), "")
                    medida = texto(
                        alimento.get("medida_caseira"),
                        "",
                    )

                    detalhe = " ".join(
                        parte for parte in (quantidade, unidade) if parte
                    )

                    if medida:
                        detalhe += f" ({medida})"

                    alimentos.append(
                        ft.Container(
                            padding=10,
                            border=ft.border.only(
                                bottom=ft.BorderSide(1, COR_BORDA)
                            ),
                            content=ft.Column(
                                [
                                    ft.Text(
                                        texto(alimento.get("nome")),
                                        weight=ft.FontWeight.BOLD,
                                        color=COR_TEXTO,
                                    ),
                                    ft.Text(
                                        detalhe,
                                        size=12,
                                        color=COR_TEXTO_SUAVE,
                                    ),
                                    ft.Text(
                                        texto(
                                            alimento.get("observacoes"),
                                            "",
                                        ),
                                        size=11,
                                        color=COR_TEXTO_SUAVE,
                                    ),
                                ],
                                spacing=3,
                            ),
                        )
                    )

                if not alimentos:
                    alimentos.append(
                        ft.Text(
                            "Nenhum alimento cadastrado nesta refeição.",
                            color=COR_TEXTO_SUAVE,
                            size=12,
                        )
                    )

                conteudo_dieta.controls.append(
                    criar_cartao(
                        conteudo=ft.Column(
                            [
                                ft.Text(
                                    texto(refeicao.get("nome"), "Refeição"),
                                    size=16,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    texto(refeicao.get("horario"), ""),
                                    size=12,
                                    color=COR_ROSA_VIBRANTE,
                                ),
                                ft.Text(
                                    texto(refeicao.get("descricao"), ""),
                                    size=12,
                                    color=COR_TEXTO_SUAVE,
                                ),
                                ft.Divider(color=COR_BORDA),
                                *alimentos,
                            ],
                            spacing=8,
                        ),
                        padding=15,
                    )
                )

            orientacoes = dados.get("orientacoes", [])

            if orientacoes:
                conteudo_dieta.controls.append(
                    criar_cartao(
                        conteudo=ft.Column(
                            [
                                ft.Text(
                                    "Orientações adicionais",
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                *[
                                    ft.Column(
                                        [
                                            ft.Text(
                                                texto(item.get("titulo")),
                                                weight=ft.FontWeight.BOLD,
                                                color=COR_TEXTO,
                                            ),
                                            ft.Text(
                                                texto(item.get("conteudo")),
                                                color=COR_TEXTO_SUAVE,
                                                selectable=True,
                                            ),
                                        ],
                                        spacing=4,
                                    )
                                    for item in orientacoes
                                ],
                            ],
                            spacing=10,
                        ),
                        padding=15,
                    )
                )

            page.update()

        except Exception as erro:
            mostrar_aviso(
                page,
                f"Erro ao carregar a dieta: {erro}",
                "erro",
            )

    try:
        dietas = Dieta.listar_para_paciente(int(usuario_id))
    except Exception as erro:
        dietas = []
        mostrar_aviso(
            page,
            f"Não foi possível consultar suas dietas: {erro}",
            "erro",
        )

    cabecalho = ft.Column(
        [
            ft.Text(
                "Minha dieta",
                size=25,
                weight=ft.FontWeight.BOLD,
                color=COR_VERDE_ESCURO,
            ),
            ft.Text(
                "Consulte seu plano alimentar publicado pela nutricionista.",
                size=13,
                color=COR_TEXTO_SUAVE,
            ),
        ],
        spacing=4,
    )

    controles = [cabecalho]

    if not dietas:
        controles.append(
            criar_cartao(
                conteudo=ft.Column(
                    [
                        ft.Icon(
                            ft.Icons.RESTAURANT_MENU,
                            size=42,
                            color=COR_VERDE_MEDIO,
                        ),
                        ft.Text(
                            "Nenhuma dieta publicada",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            "Quando sua nutricionista finalizar e publicar "
                            "uma dieta, ela aparecerá aqui.",
                            size=12,
                            color=COR_TEXTO_SUAVE,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                ),
                padding=25,
            )
        )
    else:
        for dieta in dietas:
            versao_id = dieta.get("versao_id")

            controles.append(
                criar_cartao(
                    conteudo=ft.Column(
                        [
                            ft.Text(
                                texto(
                                    dieta.get("titulo"),
                                    texto(dieta.get("nome_dieta"), "Minha dieta"),
                                ),
                                size=16,
                                weight=ft.FontWeight.BOLD,
                                color=COR_VERDE_ESCURO,
                            ),
                            ft.Text(
                                texto(dieta.get("descricao_dieta"), ""),
                                size=12,
                                color=COR_TEXTO_SUAVE,
                            ),
                            ft.Text(
                                f"Versão {texto(dieta.get('numero_versao'))}",
                                size=11,
                                color=COR_DOURADO,
                            ),
                            ft.ElevatedButton(
                                "Visualizar dieta",
                                icon=ft.Icons.VISIBILITY_OUTLINED,
                                bgcolor=COR_VERDE_ESCURO,
                                color=COR_BRANCO,
                                on_click=lambda e, vid=versao_id: carregar_dieta(vid),
                            ),
                        ],
                        spacing=9,
                    ),
                    padding=15,
                )
            )

    controles.append(conteudo_dieta)

    return ft.Column(
        controls=controles,
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
