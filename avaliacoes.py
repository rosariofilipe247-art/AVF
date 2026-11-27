import inspect
from datetime import date, datetime

import flet as ft

from database import conectar
from models.avaliacao import Avaliacao


# ============================================================
# IDENTIDADE VISUAL NUTRICARE
# ============================================================

VERDE = "#24865B"
VERDE_ESCURO = "#17613F"
VERDE_CLARO = "#E8F5EE"

ROSA = "#E98BAF"
ROSA_CLARO = "#FCEEF3"

DOURADO = "#D6AD45"
DOURADO_CLARO = "#FBF5E5"

BRANCO = "#FFFFFF"
FUNDO = "#F7F9F7"
TEXTO = "#26332C"
CINZA = "#718078"
BORDA = "#E1E8E3"
VERMELHO = "#C94C4C"


# ============================================================
# CAMPOS DE MEDIDAS
# ============================================================

CAMPOS_MEDIDAS = [
    ("peso_kg", "Peso (kg)", "composicao"),
    ("altura_m", "Altura (m)", "composicao"),
    ("imc", "IMC", "calculado"),
    ("percentual_gordura", "Percentual de gordura (%)", "composicao"),
    ("massa_magra_kg", "Massa magra (kg)", "composicao"),

    ("pescoco_cm", "Pescoço (cm)", "superior"),
    ("ombros_cm", "Ombros (cm)", "superior"),
    ("torax_cm", "Tórax (cm)", "superior"),

    ("braco_direito_cm", "Braço direito (cm)", "superior"),
    ("braco_esquerdo_cm", "Braço esquerdo (cm)", "superior"),

    ("antebraco_direito_cm", "Antebraço direito (cm)", "superior"),
    ("antebraco_esquerdo_cm", "Antebraço esquerdo (cm)", "superior"),

    ("cintura_cm", "Cintura (cm)", "central"),
    ("abdomen_cm", "Abdômen (cm)", "central"),
    ("quadril_cm", "Quadril (cm)", "central"),

    ("coxa_direita_cm", "Coxa direita (cm)", "inferior"),
    ("coxa_esquerda_cm", "Coxa esquerda (cm)", "inferior"),

    ("panturrilha_direita_cm", "Panturrilha direita (cm)", "inferior"),
    ("panturrilha_esquerda_cm", "Panturrilha esquerda (cm)", "inferior"),
]


ROTULOS_SECOES = {
    "composicao": "Composição corporal",
    "superior": "Medidas da parte superior",
    "central": "Medidas da região central",
    "inferior": "Medidas da parte inferior",
}


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def executar_metodo_compativel(metodo, **argumentos):
    assinatura = inspect.signature(metodo)

    aceita_kwargs = any(
        parametro.kind == inspect.Parameter.VAR_KEYWORD
        for parametro in assinatura.parameters.values()
    )

    if aceita_kwargs:
        return metodo(**argumentos)

    argumentos_validos = {
        nome: valor
        for nome, valor in argumentos.items()
        if nome in assinatura.parameters
    }

    return metodo(**argumentos_validos)


def obter_valor(registro, campo, padrao=""):
    if registro is None:
        return padrao

    if isinstance(registro, dict):
        return registro.get(campo, padrao)

    try:
        return registro[campo]
    except (KeyError, IndexError, TypeError):
        return getattr(registro, campo, padrao)


def formatar_data(valor):
    if not valor:
        return "Data não informada"

    try:
        data = datetime.strptime(str(valor)[:10], "%Y-%m-%d")
        return data.strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return str(valor)


def converter_medida(valor):
    if valor is None or str(valor).strip() == "":
        return None

    numero = float(str(valor).strip().replace(",", "."))

    if numero < 0:
        raise ValueError("As medidas não podem ser negativas.")

    return numero


def mostrar_aviso(page, mensagem, cor=VERDE):
    page.snack_bar = ft.SnackBar(
        content=ft.Text(mensagem, color=BRANCO),
        bgcolor=cor,
    )
    page.snack_bar.open = True
    page.update()


def fechar_dialogo(page, dialogo):
    try:
        page.close(dialogo)
    except Exception:
        dialogo.open = False
        page.update()


def abrir_dialogo(page, dialogo):
    try:
        page.open(dialogo)
    except Exception:
        page.dialog = dialogo
        dialogo.open = True
        page.update()


def criar_cartao(conteudo, padding=18):
    return ft.Container(
        content=conteudo,
        bgcolor=BRANCO,
        padding=padding,
        border_radius=14,
        border=ft.border.all(1, BORDA),
    )


def criar_titulo_secao(titulo, descricao=None):
    elementos = [
        ft.Text(
            titulo,
            size=16,
            weight=ft.FontWeight.BOLD,
            color=VERDE_ESCURO,
        )
    ]

    if descricao:
        elementos.append(
            ft.Text(
                descricao,
                size=12,
                color=CINZA,
            )
        )

    return ft.Column(
        controls=elementos,
        spacing=4,
    )


# ============================================================
# TELA DE AVALIAÇÕES DO PACIENTE
# ============================================================

def construir_tela_avaliacoes_paciente(page, usuario):
    usuario_id = int(usuario.get("id"))

    conteudo_lista = ft.Column(spacing=14)

    def abrir_detalhes_paciente(avaliacao):
        dados = [
            ft.Text(
                "Minha avaliação",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=VERDE_ESCURO,
            ),
            ft.Text(
                f"Data: {formatar_data(obter_valor(avaliacao, 'data_avaliacao'))}",
                color=CINZA,
            ),
            ft.Container(
                content=ft.Text(
                    "Avaliação finalizada",
                    color=VERDE,
                    weight=ft.FontWeight.BOLD,
                    size=12,
                ),
                bgcolor=VERDE_CLARO,
                padding=10,
                border_radius=8,
            ),
            ft.Divider(color=BORDA),
        ]

        for identificador, rotulo, tipo in CAMPOS_MEDIDAS:
            valor = obter_valor(avaliacao, identificador, None)

            if valor is None or valor == "":
                continue

            unidade = (
                " kg"
                if identificador in ("peso_kg", "massa_magra_kg")
                else " m"
                if identificador == "altura_m"
                else " %"
                if identificador == "percentual_gordura"
                else " cm"
                if identificador.endswith("_cm")
                else ""
            )

            dados.append(
                ft.Row(
                    controls=[
                        ft.Text(
                            rotulo,
                            color=CINZA,
                            expand=True,
                        ),
                        ft.Text(
                            f"{valor}{unidade}",
                            color=TEXTO,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
            )

        observacoes = obter_valor(avaliacao, "observacoes", "")

        if observacoes:
            dados.extend([
                ft.Divider(color=BORDA),
                ft.Text(
                    "Observações da nutricionista",
                    color=VERDE_ESCURO,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    str(observacoes),
                    color=TEXTO,
                ),
            ])

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Detalhes da avaliação"),
            content=ft.Container(
                width=550,
                height=480,
                content=ft.Column(
                    controls=dados,
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton(
                    "Fechar",
                    on_click=lambda e: fechar_dialogo(page, dialogo),
                ),
            ],
        )

        abrir_dialogo(page, dialogo)

    def carregar_avaliacoes_paciente():
        conteudo_lista.controls.clear()

        try:
            avaliacoes = Avaliacao.listar_para_paciente(usuario_id) or []

            if not avaliacoes:
                conteudo_lista.controls.append(
                    criar_cartao(
                        ft.Column(
                            controls=[
                                ft.Icon(
                                    ft.Icons.ASSIGNMENT_OUTLINED,
                                    size=38,
                                    color=CINZA,
                                ),
                                ft.Text(
                                    "Nenhuma avaliação disponível.",
                                    color=TEXTO,
                                    weight=ft.FontWeight.BOLD,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    "Quando sua nutricionista finalizar uma avaliação, ela aparecerá aqui.",
                                    color=CINZA,
                                    size=12,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=10,
                        ),
                        padding=25,
                    )
                )

            for avaliacao in avaliacoes:
                peso = obter_valor(avaliacao, "peso_kg", None)
                imc = obter_valor(avaliacao, "imc", None)

                resumo = []

                if peso is not None:
                    resumo.append(f"Peso: {peso} kg")

                if imc is not None:
                    resumo.append(f"IMC: {imc}")

                conteudo_lista.controls.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    width=5,
                                    height=75,
                                    bgcolor=VERDE,
                                    border_radius=5,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            "Avaliação nutricional",
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color=TEXTO,
                                        ),
                                        ft.Text(
                                            formatar_data(
                                                obter_valor(
                                                    avaliacao,
                                                    "data_avaliacao",
                                                )
                                            ),
                                            size=12,
                                            color=CINZA,
                                        ),
                                        ft.Text(
                                            "  •  ".join(resumo)
                                            if resumo
                                            else "Consulte os detalhes da avaliação.",
                                            size=12,
                                            color=CINZA,
                                        ),
                                    ],
                                    spacing=4,
                                    expand=True,
                                ),
                                ft.TextButton(
                                    "Ver detalhes",
                                    on_click=lambda e, a=avaliacao: abrir_detalhes_paciente(a),
                                ),
                            ],
                            spacing=12,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor=BRANCO,
                        padding=14,
                        border_radius=12,
                        border=ft.border.all(1, BORDA),
                    )
                )

        except Exception as erro:
            conteudo_lista.controls.append(
                ft.Text(
                    f"Erro ao carregar suas avaliações: {erro}",
                    color=VERMELHO,
                )
            )

        page.update()

    cabecalho = ft.Column(
        controls=[
            ft.Text(
                "Minhas avaliações",
                size=24,
                weight=ft.FontWeight.BOLD,
                color=VERDE_ESCURO,
            ),
            ft.Text(
                "Acompanhe suas avaliações nutricionais e medidas corporais.",
                size=12,
                color=CINZA,
            ),
        ],
        spacing=4,
    )

    conteudo = ft.Container(
        expand=True,
        bgcolor=FUNDO,
        padding=20,
        content=ft.Column(
            controls=[
                cabecalho,
                criar_titulo_secao(
                    "Meu histórico",
                    "Aqui aparecem as avaliações finalizadas pela sua nutricionista.",
                ),
                conteudo_lista,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    carregar_avaliacoes_paciente()

    return conteudo


# ============================================================
# TELA PRINCIPAL
# ============================================================

def construir_tela_avaliacoes(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
):
    perfil = str(usuario.get("perfil", "")).strip().lower()

    if perfil == "paciente":
        return construir_tela_avaliacoes_paciente(page, usuario)

    if perfil != "nutricionista":
        return ft.Container(
            padding=30,
            content=ft.Text(
                "Acesso não autorizado.",
                color=VERMELHO,
                size=16,
            ),
        )

    nutricionista_id = int(usuario.get("id"))

    conteudo_lista = ft.Column(spacing=12)

    campo_busca = ft.TextField(
        label="Buscar paciente",
        prefix_icon=ft.Icons.SEARCH,
        border_radius=10,
        border_color=BORDA,
        expand=True,
        on_change=lambda e: carregar_avaliacoes(),
    )

    filtro_estado = ft.Dropdown(
        label="Situação",
        width=180,
        border_radius=10,
        border_color=BORDA,
        options=[
            ft.dropdown.Option("TODOS", "Todas"),
            ft.dropdown.Option("RASCUNHO", "Em andamento"),
            ft.dropdown.Option("FINALIZADA", "Finalizadas"),
            ft.dropdown.Option("CANCELADA", "Canceladas"),
        ],
        value="TODOS",
        on_change=lambda e: carregar_avaliacoes(),
    )

    lista_pacientes = []

    # --------------------------------------------------------
    # PACIENTES VINCULADOS
    # --------------------------------------------------------

    def obter_pacientes():
        conexao = conectar()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                """
                SELECT p.id, p.nome
                FROM pacientes AS p
                INNER JOIN pacientes_nutricionistas AS pn
                    ON pn.paciente_id = p.id
                WHERE pn.nutricionista_id = ?
                  AND pn.ativo = 1
                  AND p.ativo = 1
                ORDER BY p.nome COLLATE NOCASE
                """,
                (nutricionista_id,),
            )

            return [
                {
                    "id": linha[0],
                    "nome": linha[1],
                }
                for linha in cursor.fetchall()
            ]

        finally:
            conexao.close()

    # --------------------------------------------------------
    # CAMPOS DO FORMULÁRIO
    # --------------------------------------------------------

    def criar_campos_medidas(valores=None):
        valores = valores or {}
        campos = {}

        for identificador, rotulo, tipo in CAMPOS_MEDIDAS:
            if tipo == "calculado":
                continue

            campos[identificador] = ft.TextField(
                label=rotulo,
                value=(
                    str(valores.get(identificador))
                    if valores.get(identificador) is not None
                    else ""
                ),
                keyboard_type=ft.KeyboardType.NUMBER,
                border_color=BORDA,
                focused_border_color=VERDE,
                border_radius=9,
                text_size=14,
                expand=True,
            )

        return campos

    def criar_bloco_medidas(campos):
        blocos = []

        for secao, titulo in ROTULOS_SECOES.items():
            campos_secao = []

            for identificador, rotulo, tipo in CAMPOS_MEDIDAS:
                if tipo == "calculado" or tipo != secao:
                    continue

                campos_secao.append(campos[identificador])

            if not campos_secao:
                continue

            linhas = []

            for indice in range(0, len(campos_secao), 2):
                grupo = campos_secao[indice:indice + 2]

                linhas.append(
                    ft.Row(
                        controls=grupo,
                        spacing=10,
                    )
                )

            blocos.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            criar_titulo_secao(titulo),
                            *linhas,
                        ],
                        spacing=12,
                    ),
                    padding=14,
                    bgcolor=FUNDO,
                    border_radius=12,
                )
            )

        return ft.Column(
            controls=blocos,
            spacing=14,
        )

    def preparar_medidas(campos):
        medidas = {}

        for identificador, campo in campos.items():
            medidas[identificador] = converter_medida(campo.value)

        peso = medidas.get("peso_kg")
        altura = medidas.get("altura_m")

        if peso and altura:
            if altura <= 0:
                raise ValueError("A altura precisa ser maior que zero.")

            medidas["imc"] = round(peso / (altura ** 2), 2)
        else:
            medidas["imc"] = None

        return medidas

    # --------------------------------------------------------
    # CADASTRAR AVALIAÇÃO
    # --------------------------------------------------------

    def abrir_cadastro(e=None):
        if not lista_pacientes:
            mostrar_aviso(
                page,
                "Cadastre ou vincule um paciente antes de continuar.",
                VERMELHO,
            )
            return

        seletor_paciente = ft.Dropdown(
            label="Selecione o paciente",
            border_color=BORDA,
            border_radius=9,
            options=[
                ft.dropdown.Option(
                    str(paciente["id"]),
                    paciente["nome"],
                )
                for paciente in lista_pacientes
            ],
        )

        campo_data = ft.TextField(
            label="Data da avaliação",
            value=date.today().isoformat(),
            border_color=BORDA,
            border_radius=9,
        )

        campo_observacoes = ft.TextField(
            label="Observações",
            multiline=True,
            min_lines=3,
            max_lines=5,
            border_color=BORDA,
            border_radius=9,
        )

        campos = criar_campos_medidas()

        def salvar_avaliacao(ev):
            try:
                if not seletor_paciente.value:
                    raise ValueError("Selecione um paciente.")

                data_avaliacao = campo_data.value.strip()
                datetime.strptime(data_avaliacao, "%Y-%m-%d")

                medidas = preparar_medidas(campos)

                executar_metodo_compativel(
                    Avaliacao.cadastrar,
                    paciente_id=int(seletor_paciente.value),
                    nutricionista_id=nutricionista_id,
                    data_avaliacao=data_avaliacao,
                    observacoes=campo_observacoes.value.strip(),
                    **medidas,
                )

                fechar_dialogo(page, dialogo)
                mostrar_aviso(page, "Avaliação cadastrada com sucesso!")
                carregar_avaliacoes()

            except ValueError as erro:
                mostrar_aviso(page, str(erro), VERMELHO)

            except Exception as erro:
                mostrar_aviso(
                    page,
                    f"Não foi possível salvar: {erro}",
                    VERMELHO,
                )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Nova avaliação",
                color=VERDE_ESCURO,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=650,
                height=520,
                content=ft.Column(
                    controls=[
                        seletor_paciente,
                        campo_data,
                        criar_titulo_secao(
                            "Dados e medidas corporais",
                            "Preencha os campos disponíveis para o paciente.",
                        ),
                        criar_bloco_medidas(campos),
                        campo_observacoes,
                    ],
                    spacing=14,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
                ft.ElevatedButton(
                    "Salvar avaliação",
                    bgcolor=VERDE,
                    color=BRANCO,
                    on_click=salvar_avaliacao,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # DETALHES DA AVALIAÇÃO
    # --------------------------------------------------------

    def abrir_detalhes(avaliacao):
        estado = str(
            obter_valor(avaliacao, "estado", "RASCUNHO")
        ).upper()

        paciente_nome = obter_valor(
            avaliacao,
            "nome_paciente",
            "Paciente",
        )

        dados = [
            ft.Text(
                str(paciente_nome),
                size=19,
                weight=ft.FontWeight.BOLD,
                color=VERDE_ESCURO,
            ),
            ft.Text(
                f"Data: {formatar_data(obter_valor(avaliacao, 'data_avaliacao'))}",
                color=CINZA,
            ),
            ft.Text(
                f"Situação: {estado.replace('_', ' ').title()}",
                color=VERDE if estado == "FINALIZADA" else DOURADO,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Divider(color=BORDA),
        ]

        for identificador_medida, rotulo, tipo in CAMPOS_MEDIDAS:
            valor = obter_valor(avaliacao, identificador_medida)

            if valor is None or valor == "":
                continue

            unidade = (
                " kg" if identificador_medida in ("peso_kg", "massa_magra_kg")
                else " m" if identificador_medida == "altura_m"
                else " %" if identificador_medida == "percentual_gordura"
                else " cm" if identificador_medida.endswith("_cm")
                else ""
            )

            dados.append(
                ft.Row(
                    controls=[
                        ft.Text(rotulo, color=CINZA, expand=True),
                        ft.Text(
                            f"{valor}{unidade}",
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
            )

        observacoes = obter_valor(avaliacao, "observacoes")

        if observacoes:
            dados.extend([
                ft.Divider(color=BORDA),
                ft.Text(
                    "Observações",
                    weight=ft.FontWeight.BOLD,
                    color=VERDE_ESCURO,
                ),
                ft.Text(str(observacoes), color=TEXTO),
            ])

        botoes = []

        if estado in ("RASCUNHO", "FINALIZADA"):
            botoes.append(
                ft.ElevatedButton(
                    "Editar",
                    bgcolor=VERDE,
                    color=BRANCO,
                    on_click=lambda ev: editar_avaliacao(avaliacao),
                )
            )

        if estado == "RASCUNHO":
            botoes.extend([
                ft.OutlinedButton(
                    "Finalizar",
                    on_click=lambda ev: confirmar_finalizacao(avaliacao),
                ),
                ft.OutlinedButton(
                    "Cancelar avaliação",
                    on_click=lambda ev: confirmar_cancelamento(avaliacao),
                ),
            ])

        botoes.append(
            ft.OutlinedButton(
                "Excluir",
                style=ft.ButtonStyle(color=VERMELHO),
                on_click=lambda ev: confirmar_exclusao(avaliacao),
            )
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Detalhes da avaliação"),
            content=ft.Container(
                width=550,
                height=480,
                content=ft.Column(
                    controls=dados,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=9,
                ),
            ),
            actions=[
                *botoes,
                ft.TextButton(
                    "Fechar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # EDITAR AVALIAÇÃO
    # --------------------------------------------------------

    def editar_avaliacao(avaliacao):
        identificador = int(obter_valor(avaliacao, "id"))
        estado = str(
            obter_valor(avaliacao, "estado", "RASCUNHO")
        ).upper()

        if estado not in ("RASCUNHO", "FINALIZADA"):
            mostrar_aviso(
                page,
                "Não é possível editar uma avaliação cancelada.",
                VERMELHO,
            )
            return

        valores = {
            campo: obter_valor(avaliacao, campo)
            for campo, rotulo, tipo in CAMPOS_MEDIDAS
        }

        campo_data = ft.TextField(
            label="Data da avaliação",
            value=str(
                obter_valor(
                    avaliacao,
                    "data_avaliacao",
                    date.today().isoformat(),
                )
            )[:10],
            border_color=BORDA,
            border_radius=9,
        )

        campo_observacoes = ft.TextField(
            label="Observações",
            value=str(obter_valor(avaliacao, "observacoes", "") or ""),
            multiline=True,
            min_lines=3,
            max_lines=5,
            border_color=BORDA,
            border_radius=9,
        )

        campos = criar_campos_medidas(valores)

        def salvar_edicao(ev):
            try:
                data_avaliacao = campo_data.value.strip()
                datetime.strptime(data_avaliacao, "%Y-%m-%d")

                medidas = preparar_medidas(campos)

                executar_metodo_compativel(
                    Avaliacao.atualizar,
                    avaliacao_id=identificador,
                    data_avaliacao=data_avaliacao,
                    observacoes=campo_observacoes.value.strip(),
                    nutricionista_id=nutricionista_id,
                    **medidas,
                )

                fechar_dialogo(page, dialogo)
                mostrar_aviso(page, "Avaliação atualizada com sucesso!")
                carregar_avaliacoes()

            except ValueError as erro:
                mostrar_aviso(page, str(erro), VERMELHO)

            except Exception as erro:
                mostrar_aviso(
                    page,
                    f"Não foi possível atualizar: {erro}",
                    VERMELHO,
                )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Editar avaliação",
                color=VERDE_ESCURO,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=650,
                height=520,
                content=ft.Column(
                    controls=[
                        campo_data,
                        criar_titulo_secao(
                            "Medidas corporais",
                            "Os campos podem ser atualizados.",
                        ),
                        criar_bloco_medidas(campos),
                        campo_observacoes,
                    ],
                    spacing=14,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton(
                    "Voltar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
                ft.ElevatedButton(
                    "Salvar alterações",
                    bgcolor=VERDE,
                    color=BRANCO,
                    on_click=salvar_edicao,
                ),
            ],
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # EXCLUIR AVALIAÇÃO
    # --------------------------------------------------------

    def confirmar_exclusao(avaliacao):
        identificador = int(obter_valor(avaliacao, "id"))

        def excluir(ev):
            try:
                executar_metodo_compativel(
                    Avaliacao.excluir,
                    avaliacao_id=identificador,
                    nutricionista_id=nutricionista_id,
                )

                fechar_dialogo(page, dialogo)
                mostrar_aviso(page, "Avaliação excluída com sucesso!")
                carregar_avaliacoes()

            except Exception as erro:
                mostrar_aviso(
                    page,
                    f"Não foi possível excluir: {erro}",
                    VERMELHO,
                )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar exclusão"),
            content=ft.Text(
                "Tem certeza de que deseja excluir esta avaliação? "
                "Esta ação não poderá ser desfeita."
            ),
            actions=[
                ft.TextButton(
                    "Voltar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
                ft.ElevatedButton(
                    "Excluir",
                    bgcolor=VERMELHO,
                    color=BRANCO,
                    on_click=excluir,
                ),
            ],
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # FINALIZAR AVALIAÇÃO
    # --------------------------------------------------------

    def confirmar_finalizacao(avaliacao):
        identificador = int(obter_valor(avaliacao, "id"))

        def finalizar(ev):
            try:
                executar_metodo_compativel(
                    Avaliacao.finalizar,
                    avaliacao_id=identificador,
                    nutricionista_id=nutricionista_id,
                )

                fechar_dialogo(page, dialogo)
                mostrar_aviso(page, "Avaliação finalizada com sucesso!")
                carregar_avaliacoes()

            except Exception as erro:
                mostrar_aviso(
                    page,
                    f"Não foi possível finalizar: {erro}",
                    VERMELHO,
                )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Finalizar avaliação"),
            content=ft.Text(
                "Deseja finalizar esta avaliação? "
                "Ela ficará disponível para o paciente."
            ),
            actions=[
                ft.TextButton(
                    "Voltar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
                ft.ElevatedButton(
                    "Finalizar",
                    bgcolor=VERDE,
                    color=BRANCO,
                    on_click=finalizar,
                ),
            ],
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # CANCELAR AVALIAÇÃO
    # --------------------------------------------------------

    def confirmar_cancelamento(avaliacao):
        identificador = int(obter_valor(avaliacao, "id"))

        def cancelar(ev):
            try:
                executar_metodo_compativel(
                    Avaliacao.cancelar,
                    avaliacao_id=identificador,
                    nutricionista_id=nutricionista_id,
                )

                fechar_dialogo(page, dialogo)
                mostrar_aviso(page, "Avaliação cancelada.")
                carregar_avaliacoes()

            except Exception as erro:
                mostrar_aviso(
                    page,
                    f"Não foi possível cancelar: {erro}",
                    VERMELHO,
                )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Cancelar avaliação"),
            content=ft.Text(
                "Deseja realmente cancelar esta avaliação?"
            ),
            actions=[
                ft.TextButton(
                    "Voltar",
                    on_click=lambda ev: fechar_dialogo(page, dialogo),
                ),
                ft.ElevatedButton(
                    "Confirmar cancelamento",
                    bgcolor=VERMELHO,
                    color=BRANCO,
                    on_click=cancelar,
                ),
            ],
        )

        abrir_dialogo(page, dialogo)

    # --------------------------------------------------------
    # LISTAGEM
    # --------------------------------------------------------

    def carregar_avaliacoes():
        conteudo_lista.controls.clear()

        try:
            estado = filtro_estado.value

            argumentos = {
                "nutricionista_id": nutricionista_id,
            }

            if estado and estado != "TODOS":
                argumentos["estado"] = estado

            avaliacoes = executar_metodo_compativel(
                Avaliacao.listar,
                **argumentos,
            ) or []

            termo = (campo_busca.value or "").strip().lower()

            if termo:
                avaliacoes = [
                    avaliacao
                    for avaliacao in avaliacoes
                    if termo in str(
                        obter_valor(
                            avaliacao,
                            "nome_paciente",
                            "",
                        )
                    ).lower()
                ]

            if not avaliacoes:
                conteudo_lista.controls.append(
                    criar_cartao(
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Nenhuma avaliação encontrada.",
                                    color=CINZA,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(
                                    "Cadastre uma nova avaliação para começar.",
                                    color=CINZA,
                                    size=12,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=25,
                    )
                )

            for avaliacao in avaliacoes:
                estado_avaliacao = str(
                    obter_valor(avaliacao, "estado", "RASCUNHO")
                ).upper()

                cor_estado = (
                    VERDE
                    if estado_avaliacao == "FINALIZADA"
                    else DOURADO
                    if estado_avaliacao == "RASCUNHO"
                    else VERMELHO
                )

                nome = obter_valor(
                    avaliacao,
                    "nome_paciente",
                    "Paciente",
                )

                data = formatar_data(
                    obter_valor(avaliacao, "data_avaliacao")
                )

                peso = obter_valor(avaliacao, "peso_kg")
                imc = obter_valor(avaliacao, "imc")

                resumo = []

                if peso is not None:
                    resumo.append(f"Peso: {peso} kg")

                if imc is not None:
                    resumo.append(f"IMC: {imc}")

                conteudo_lista.controls.append(
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    width=5,
                                    height=75,
                                    bgcolor=cor_estado,
                                    border_radius=5,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            str(nome),
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color=TEXTO,
                                        ),
                                        ft.Text(
                                            data,
                                            size=12,
                                            color=CINZA,
                                        ),
                                        ft.Text(
                                            "  •  ".join(resumo)
                                            if resumo
                                            else "Medidas ainda não informadas",
                                            size=12,
                                            color=CINZA,
                                        ),
                                    ],
                                    spacing=4,
                                    expand=True,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            estado_avaliacao.replace(
                                                "_", " "
                                            ).title(),
                                            color=cor_estado,
                                            size=11,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                        ft.TextButton(
                                            "Ver detalhes",
                                            on_click=lambda ev, a=avaliacao: abrir_detalhes(a),
                                        ),
                                    ],
                                    horizontal_alignment=ft.CrossAxisAlignment.END,
                                    spacing=3,
                                ),
                            ],
                            spacing=12,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        bgcolor=BRANCO,
                        padding=14,
                        border_radius=12,
                        border=ft.border.all(1, BORDA),
                    )
                )

        except Exception as erro:
            conteudo_lista.controls.append(
                ft.Text(
                    f"Erro ao carregar avaliações: {erro}",
                    color=VERMELHO,
                )
            )

        page.update()

    # --------------------------------------------------------
    # CABEÇALHO E ESTRUTURA DA TELA
    # --------------------------------------------------------

    try:
        lista_pacientes = obter_pacientes()
    except Exception as erro:
        mostrar_aviso(
            page,
            f"Erro ao carregar pacientes: {erro}",
            VERMELHO,
        )
        lista_pacientes = []

    cabecalho = ft.Container(
        content=ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            "Avaliações",
                            size=24,
                            weight=ft.FontWeight.BOLD,
                            color=VERDE_ESCURO,
                        ),
                        ft.Text(
                            "Acompanhe as avaliações nutricionais e físicas dos pacientes.",
                            size=12,
                            color=CINZA,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
                ft.ElevatedButton(
                    "Nova avaliação",
                    icon=ft.Icons.ADD,
                    bgcolor=VERDE,
                    color=BRANCO,
                    on_click=abrir_cadastro,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.only(bottom=10),
    )

    filtros = ft.Row(
        controls=[
            campo_busca,
            filtro_estado,
        ],
        spacing=10,
    )

    conteudo = ft.Container(
        expand=True,
        bgcolor=FUNDO,
        padding=20,
        content=ft.Column(
            controls=[
                cabecalho,
                criar_cartao(filtros),
                criar_titulo_secao(
                    "Histórico de avaliações",
                    "Consulte, edite e acompanhe os registros dos pacientes.",
                ),
                conteudo_lista,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    carregar_avaliacoes()

    return conteudo