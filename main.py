
from __future__ import annotations

import importlib
import traceback

import flet as ft

from views.login import construir_tela_login
from views.dashboard import construir_dashboard
from views.pacientes import construir_tela_pacientes
from views.avaliacoes import construir_tela_avaliacoes
from views.graficos import construir_tela_graficos
from views.dietas import construir_tela_dietas
from views.mensagem import construir_tela_mensagens
from views.area_paciente import construir_area_paciente
from views.arquivos import construir_tela_arquivos
from views.tabelas import construir_tela_tabelas

from views.componentes import (
    COR_FUNDO,
    COR_VERDE_ESCURO,
    COR_TEXTO,
    construir_layout_principal,
    mostrar_aviso,
)


class Aplicacao:
    def __init__(self, page: ft.Page):
        self.page = page
        self.usuario: dict | None = None
        self.aba_ativa = "dashboard"

        self._configurar_janela()
        self._inicializar_banco()
        self.mostrar_login()

    def _configurar_janela(self):
        self.page.title = "NutriCare"
        self.page.bgcolor = COR_FUNDO
        self.page.padding = 0
        self.page.theme_mode = ft.ThemeMode.LIGHT

        try:
            self.page.window_min_width = 360
            self.page.window_min_height = 600
            self.page.window_width = 1280
            self.page.window_height = 820
        except Exception:
            pass

    def _inicializar_banco(self):
        try:
            modulo = importlib.import_module("database")

            nomes_possiveis = (
                "inicializar_banco",
                "inicializar",
                "criar_banco",
                "iniciar_banco",
                "init_db",
            )

            for nome in nomes_possiveis:
                funcao = getattr(modulo, nome, None)

                if callable(funcao):
                    funcao()
                    print(f"[BANCO] Rotina '{nome}' executada.")
                    return

            print("[BANCO] Módulo database carregado.")

        except Exception as erro:
            print(
                f"[BANCO] Não foi possível inicializar automaticamente: {erro}"
            )
            traceback.print_exc()

            self._mostrar_erro(
                "Não foi possível preparar o banco de dados. "
                "Confira o terminal do VS Code."
            )

    def mostrar_login(self):
        self.usuario = None
        self.aba_ativa = "dashboard"
        self.page.clean()

        try:
            tela = construir_tela_login(
                self.page,
                self._ao_logar,
            )
            self._adicionar_controle(tela)

        except Exception as erro:
            self._mostrar_erro_detalhado(
                "Erro ao abrir a tela de login",
                erro,
            )

    def _ao_logar(self, resultado, *args, **kwargs):
        try:
            dados = resultado

            if (
                isinstance(resultado, dict)
                and isinstance(resultado.get("usuario"), dict)
            ):
                dados = resultado["usuario"]

            if not isinstance(dados, dict):
                raise TypeError(
                    "A tela de login precisa retornar os dados "
                    "do usuário em um dicionário."
                )

            usuario = dict(dados)

            if not usuario.get("id"):
                raise ValueError(
                    "O usuário autenticado não possui um ID."
                )

            perfil = str(
                usuario.get("perfil", "")
            ).strip().lower()

            if perfil not in ("nutricionista", "paciente"):
                raise ValueError("Perfil de acesso inválido.")

            usuario["perfil"] = perfil
            self.usuario = usuario

            destino = (
                "dashboard"
                if perfil == "nutricionista"
                else "area_paciente"
            )

            self.abrir_tela(destino)

        except Exception as erro:
            self._mostrar_erro_detalhado(
                "Não foi possível iniciar a sessão",
                erro,
            )

    def sair(self, e=None):
        self.usuario = None
        self.mostrar_login()

    def trocar_aba(self, destino: str):
        if not self.usuario:
            self.mostrar_login()
            return

        destino = str(destino or "").strip().lower()

        if not destino:
            return

        perfil = self.usuario.get("perfil")

        telas_paciente = {
            "area_paciente",
            "avaliacoes",
            "dietas",
            "graficos",
            "tabelas",
            "arquivos",
            "mensagens",
        }

        telas_nutricionista = {
            "dashboard",
            "pacientes",
            "avaliacoes",
            "dietas",
            "graficos",
            "mensagens",
        }

        permitidas = (
            telas_paciente
            if perfil == "paciente"
            else telas_nutricionista
        )

        if destino not in permitidas:
            mostrar_aviso(
                self.page,
                "Você não tem permissão para acessar essa área.",
                "info",
            )
            return

        self.abrir_tela(destino)

    def _usuario_para_tela(self, perfil_maiusculo=False):
        usuario = dict(self.usuario or {})

        if perfil_maiusculo:
            usuario["perfil"] = str(
                usuario.get("perfil", "")
            ).upper()
        else:
            usuario["perfil"] = str(
                usuario.get("perfil", "")
            ).lower()

        return usuario

    def abrir_tela(self, destino: str):
        if not self.usuario:
            self.mostrar_login()
            return

        perfil = self.usuario.get("perfil")
        usuario = self._usuario_para_tela()

        self.aba_ativa = destino
        self.page.clean()

        try:
            if destino == "area_paciente":
                if perfil != "paciente":
                    self._tela_indisponivel()
                    return

                conteudo = construir_area_paciente(
                    self.page,
                    self._usuario_para_tela(
                        perfil_maiusculo=True
                    ),
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            elif destino == "dashboard":
                if perfil != "nutricionista":
                    self._tela_indisponivel()
                    return

                conteudo = construir_dashboard(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                )

            elif destino == "pacientes":
                if perfil != "nutricionista":
                    self._tela_indisponivel()
                    return

                conteudo = construir_tela_pacientes(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                )

            elif destino == "avaliacoes":
                conteudo = construir_tela_avaliacoes(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                )

            elif destino == "dietas":
                conteudo = construir_tela_dietas(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            elif destino == "graficos":
                conteudo = construir_tela_graficos(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            elif destino == "mensagens":
                conteudo = construir_tela_mensagens(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            elif destino == "arquivos":
                if perfil != "paciente":
                    self._tela_indisponivel()
                    return

                conteudo = construir_tela_arquivos(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            elif destino == "tabelas":
                if perfil != "paciente":
                    self._tela_indisponivel()
                    return

                conteudo = construir_tela_tabelas(
                    self.page,
                    usuario,
                    ao_trocar_aba=self.trocar_aba,
                    ao_sair=self.sair,
                )

            else:
                self._tela_indisponivel()
                return

            if conteudo is None:
                raise ValueError(
                    f"A tela '{destino}' não retornou um componente."
                )

            if destino in (
                "mensagens",
                "dietas",
                "graficos",
                "tabelas",
            ):
                self._adicionar_controle(conteudo)
                return

            layout = construir_layout_principal(
                page=self.page,
                usuario=usuario,
                aba_ativa=destino,
                conteudo_principal=conteudo,
                ao_trocar_aba=self.trocar_aba,
                ao_sair=self.sair,
            )

            self._adicionar_controle(layout)

        except Exception as erro:
            self._mostrar_erro_detalhado(
                f"Erro ao abrir a tela '{destino}'",
                erro,
            )

    def _adicionar_controle(self, controle):
        if controle is None:
            raise ValueError(
                "A tela chamada não retornou um componente."
            )

        self.page.add(controle)
        self.page.update()

    def _tela_indisponivel(self):
        conteudo = ft.Container(
            expand=True,
            alignment=ft.alignment.center,
            padding=30,
            content=ft.Column(
                [
                    ft.Icon(
                        ft.Icons.CONSTRUCTION_ROUNDED,
                        size=48,
                        color=COR_VERDE_ESCURO,
                    ),
                    ft.Text(
                        "Área em preparação",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=COR_VERDE_ESCURO,
                    ),
                    ft.Text(
                        "Esta tela ainda precisa ser conectada.",
                        size=13,
                        color=COR_TEXTO,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.ElevatedButton(
                        "Voltar ao início",
                        on_click=lambda e: self.trocar_aba(
                            "dashboard"
                            if self.usuario.get("perfil")
                            == "nutricionista"
                            else "area_paciente"
                        ),
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=14,
            ),
        )

        if self.usuario:
            layout = construir_layout_principal(
                page=self.page,
                usuario=self._usuario_para_tela(),
                aba_ativa=self.aba_ativa,
                conteudo_principal=conteudo,
                ao_trocar_aba=self.trocar_aba,
                ao_sair=self.sair,
            )

            self._adicionar_controle(layout)
        else:
            self._adicionar_controle(conteudo)

    def _mostrar_erro(self, mensagem: str):
        try:
            mostrar_aviso(
                self.page,
                mensagem,
                "erro",
            )
        except Exception:
            print(mensagem)

    def _mostrar_erro_detalhado(
        self,
        titulo: str,
        erro: Exception,
    ):
        print("\n" + "=" * 65)
        print(titulo)
        traceback.print_exc()
        print("=" * 65 + "\n")

        self.page.clean()

        self.page.add(
            ft.Container(
                expand=True,
                alignment=ft.alignment.center,
                padding=25,
                content=ft.Column(
                    [
                        ft.Icon(
                            ft.Icons.ERROR_OUTLINE_ROUNDED,
                            size=48,
                            color="#B94A48",
                        ),
                        ft.Text(
                            titulo,
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Text(
                            str(erro),
                            size=12,
                            color=COR_TEXTO,
                            selectable=True,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.ElevatedButton(
                            "Voltar ao login",
                            on_click=lambda e: self.mostrar_login(),
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=14,
                ),
            )
        )

        self.page.update()


def main(page: ft.Page):
    Aplicacao(page)


if __name__ == "__main__":
    ft.app(target=main)
