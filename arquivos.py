
from __future__ import annotations

import base64
from datetime import datetime
from pathlib import Path

import flet as ft

from models.arquivo import Arquivo
from services.armazenamento import Armazenamento

from views.componentes import (
    COR_VERDE_ESCURO,
    COR_TEXTO,
)


def construir_tela_arquivos(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
    ao_sair=None,
):
    """
    Tela de consulta dos arquivos do paciente.

    O paciente pode consultar seus documentos e visualizar imagens.
    Não pode cadastrar, editar ou excluir arquivos.
    """

    paciente_id = usuario.get("id")

    lista_arquivos = ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    mensagem_status = ft.Text(
        "",
        size=12,
        color=COR_TEXTO,
    )

    def formatar_tamanho(tamanho):
        try:
            tamanho = int(tamanho)
        except (TypeError, ValueError):
            return "Tamanho não informado"

        if tamanho < 1024:
            return f"{tamanho} bytes"

        if tamanho < 1024 * 1024:
            return f"{tamanho / 1024:.1f} KB"

        return f"{tamanho / (1024 * 1024):.1f} MB"

    def formatar_data(valor):
        if not valor:
            return "Data não informada"

        if isinstance(valor, datetime):
            return valor.strftime("%d/%m/%Y às %H:%M")

        try:
            data = datetime.fromisoformat(
                str(valor).replace("Z", "+00:00")
            )
            return data.strftime("%d/%m/%Y às %H:%M")
        except (TypeError, ValueError):
            return str(valor)

    def mostrar_imagem(arquivo):
        try:
            caminho = arquivo.get("caminho_arquivo")

            if not caminho:
                raise ValueError("Caminho do arquivo não informado.")

            conteudo = Armazenamento.ler_arquivo(caminho)

            imagem_base64 = base64.b64encode(
                conteudo
            ).decode("utf-8")

            nome = arquivo.get(
                "nome_original",
                "Imagem",
            )

            dialogo = ft.AlertDialog(
                modal=True,
                title=ft.Text(nome),
                content=ft.Container(
                    width=600,
                    height=450,
                    content=ft.Image(
                        src_base64=imagem_base64,
                        fit=ft.ImageFit.CONTAIN,
                        width=600,
                        height=450,
                    ),
                ),
                actions=[
                    ft.TextButton(
                        "Fechar",
                        on_click=lambda e: fechar_dialogo(),
                    ),
                ],
            )

            page.open(dialogo)

        except Exception as erro:
            mostrar_status(
                f"Não foi possível visualizar a imagem: {erro}",
                erro=True,
            )

    def fechar_dialogo():
        page.pop_dialog()

    def mostrar_status(texto, erro=False):
        mensagem_status.value = texto
        mensagem_status.color = (
            "#B94A48" if erro else COR_VERDE_ESCURO
        )
        page.update()

    def criar_cartao(arquivo):
        nome = arquivo.get(
            "nome_original",
            "Arquivo sem nome",
        )

        caminho = arquivo.get("caminho_arquivo", "")
        tamanho = arquivo.get("tamanho_bytes", 0)
        data = arquivo.get("criado_em")

        extensao = Path(nome).suffix.lower()

        if extensao in (".png", ".jpg", ".jpeg", ".webp"):
            icone = ft.Icons.IMAGE_OUTLINED
            acao = lambda e: mostrar_imagem(arquivo)
            texto_acao = "Visualizar"
        elif extensao == ".pdf":
            icone = ft.Icons.PICTURE_AS_PDF_OUTLINED
            acao = None
            texto_acao = "PDF"
        else:
            icone = ft.Icons.INSERT_DRIVE_FILE_OUTLINED
            acao = None
            texto_acao = "Documento"

        controles = [
            ft.Icon(
                icone,
                size=32,
                color=COR_VERDE_ESCURO,
            ),
            ft.Column(
                [
                    ft.Text(
                        nome,
                        size=14,
                        weight=ft.FontWeight.BOLD,
                        color=COR_VERDE_ESCURO,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        formatar_tamanho(tamanho),
                        size=11,
                        color=COR_TEXTO,
                    ),
                    ft.Text(
                        formatar_data(data),
                        size=11,
                        color=COR_TEXTO,
                    ),
                ],
                spacing=3,
                expand=True,
            ),
        ]

        if acao:
            controles.append(
                ft.TextButton(
                    texto_acao,
                    on_click=acao,
                )
            )

        return ft.Container(
            padding=15,
            border=ft.border.all(1, "#E3EAE5"),
            border_radius=12,
            bgcolor="#FFFFFF",
            content=ft.Row(
                controles,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
        )

    def carregar_arquivos(e=None):
        lista_arquivos.controls.clear()

        if not paciente_id:
            mostrar_status(
                "Não foi possível identificar o paciente.",
                erro=True,
            )
            return

        try:
            arquivos = Arquivo.listar_por_paciente(
                paciente_id
            )

            if not arquivos:
                lista_arquivos.controls.append(
                    ft.Container(
                        padding=25,
                        alignment=ft.alignment.center,
                        content=ft.Column(
                            [
                                ft.Icon(
                                    ft.Icons.FOLDER_OPEN_OUTLINED,
                                    size=48,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Nenhum arquivo disponível",
                                    size=16,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Quando a nutricionista disponibilizar "
                                    "documentos, eles aparecerão aqui.",
                                    size=12,
                                    color=COR_TEXTO,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                            horizontal_alignment=(
                                ft.CrossAxisAlignment.CENTER
                            ),
                            spacing=10,
                        ),
                    )
                )
            else:
                for arquivo in arquivos:
                    caminho = arquivo.get("caminho_arquivo")

                    if not caminho:
                        continue

                    if not Armazenamento.arquivo_existe(caminho):
                        continue

                    lista_arquivos.controls.append(
                        criar_cartao(arquivo)
                    )

                if not lista_arquivos.controls:
                    lista_arquivos.controls.append(
                        ft.Text(
                            "Os registros encontrados não possuem "
                            "arquivos físicos disponíveis.",
                            color=COR_TEXTO,
                            size=13,
                        )
                    )

            mensagem_status.value = (
                f"{len(lista_arquivos.controls)} item(ns) exibido(s)."
            )
            mensagem_status.color = COR_VERDE_ESCURO

        except Exception as erro:
            lista_arquivos.controls.append(
                ft.Text(
                    "Não foi possível carregar seus arquivos.",
                    color="#B94A48",
                )
            )

            mensagem_status.value = str(erro)
            mensagem_status.color = "#B94A48"

        page.update()

    cabecalho = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        "Meus arquivos",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=COR_VERDE_ESCURO,
                    ),
                    ft.Text(
                        "Consulte os documentos disponibilizados "
                        "pela sua nutricionista.",
                        size=12,
                        color=COR_TEXTO,
                    ),
                ],
                spacing=4,
                expand=True,
            ),
            ft.IconButton(
                icon=ft.Icons.REFRESH_ROUNDED,
                tooltip="Atualizar arquivos",
                on_click=carregar_arquivos,
                icon_color=COR_VERDE_ESCURO,
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    conteudo = ft.Column(
        [
            cabecalho,
            ft.Divider(color="#E3EAE5"),
            mensagem_status,
            lista_arquivos,
        ],
        spacing=15,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    carregar_arquivos()

    return ft.Container(
        content=conteudo,
        padding=20,
        expand=True,
        bgcolor="#FFFFFF",
        border_radius=12,
    )
