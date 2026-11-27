import flet as ft

from database import conectar
from models.dieta import Dieta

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
    criar_cartao,
    criar_botao_primario,
    criar_botao_destaque,
    criar_campo_texto,
    mostrar_aviso,
    construir_layout_principal,
)


def _construir_tela_dietas_paciente(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
    ao_sair=None,
):
    """
    Área de consulta de dietas do paciente.
    Exibe somente dietas publicadas vinculadas à conta autenticada.
    Não permite cadastrar, editar ou publicar dietas.
    """

    usuario_id = usuario.get("id")

    if not usuario_id:
        raise ValueError("Não foi possível identificar o paciente logado.")

    def valor_texto(valor, padrao="—"):
        texto = str(valor or "").strip()
        return texto if texto else padrao

    def data_formatada(valor):
        if not valor:
            return "Não informada"
        return str(valor).replace("T", " ")[:16]

    def caixa_vazia(icone, titulo, descricao):
        return ft.Container(
            padding=24,
            alignment=ft.alignment.center,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(icone, size=38, color=COR_TEXTO_SUAVE),
                    ft.Text(
                        titulo,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        color=COR_TEXTO,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        descricao,
                        size=12,
                        color=COR_TEXTO_SUAVE,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

    def cartao_secao(titulo, icone, controles):
        return criar_cartao(
            padding=16,
            conteudo=ft.Column(
                spacing=11,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(
                                icone,
                                color=COR_VERDE_ESCURO,
                                size=21,
                            ),
                            ft.Text(
                                titulo,
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color=COR_VERDE_ESCURO,
                            ),
                        ],
                    ),
                    *controles,
                ],
            ),
        )

    painel_detalhes = ft.Column(spacing=14)
    lista_dietas = ft.Column(spacing=10)

    estado = {
        "dietas": [],
        "dieta_selecionada": None,
    }

    def carregar_dietas():
        """
        O método recebe o ID do usuário autenticado,
        não o ID interno do cadastro do paciente.
        """
        resultado = Dieta.listar_para_paciente(usuario_id)
        estado["dietas"] = [
            dict(item) for item in (resultado or [])
        ]

    def mostrar_dieta(dieta):
        painel_detalhes.controls.clear()

        try:
            versao = Dieta.buscar_versao_completa(
                dieta["versao_id"]
            )

            if not versao:
                painel_detalhes.controls.append(
                    caixa_vazia(
                        ft.Icons.ERROR_OUTLINE_ROUNDED,
                        "Dieta não encontrada",
                        "Não foi possível carregar os detalhes desta dieta.",
                    )
                )
                page.update()
                return

            versao = dict(versao)

            painel_detalhes.controls.append(
                cartao_secao(
                    "Informações da dieta",
                    ft.Icons.RESTAURANT_MENU_ROUNDED,
                    [
                        ft.Text(
                            valor_texto(dieta.get("nome_dieta")),
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=COR_TEXTO,
                        ),
                        ft.Text(
                            valor_texto(
                                dieta.get("descricao_dieta"),
                                "Plano alimentar elaborado pela nutricionista.",
                            ),
                            size=13,
                            color=COR_TEXTO,
                        ),
                        ft.Row(
                            wrap=True,
                            spacing=8,
                            controls=[
                                ft.Container(
                                    padding=ft.padding.symmetric(
                                        horizontal=10,
                                        vertical=6,
                                    ),
                                    border_radius=18,
                                    bgcolor=COR_VERDE_MENTA,
                                    content=ft.Text(
                                        "Publicada",
                                        size=11,
                                        color=COR_SUCESSO,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ),
                                ft.Text(
                                    f"Versão {dieta.get('numero_versao', '—')}",
                                    size=11,
                                    color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                        ft.Text(
                            f"Publicada em: {data_formatada(dieta.get('publicada_em'))}",
                            size=11,
                            color=COR_TEXTO_SUAVE,
                        ),
                    ],
                )
            )

            refeicoes = versao.get("refeicoes", [])
            controles_refeicoes = []

            for refeicao in refeicoes:
                alimentos = []

                for alimento in refeicao.get("alimentos", []):
                    quantidade = alimento.get("quantidade")
                    unidade = alimento.get("unidade")
                    medida = alimento.get("medida_caseira")

                    complemento = " ".join(
                        str(valor)
                        for valor in (quantidade, unidade)
                        if valor not in (None, "")
                    )

                    if medida:
                        complemento = (
                            f"{complemento} ({medida})"
                            if complemento
                            else str(medida)
                        )

                    nome_alimento = valor_texto(
                        alimento.get("nome")
                    )

                    if complemento:
                        nome_alimento += f" — {complemento}"

                    alimentos.append(
                        ft.Row(
                            spacing=7,
                            vertical_alignment=ft.CrossAxisAlignment.START,
                            controls=[
                                ft.Icon(
                                    ft.Icons.CIRCLE,
                                    size=7,
                                    color=COR_DOURADO,
                                ),
                                ft.Text(
                                    nome_alimento,
                                    size=12,
                                    color=COR_TEXTO,
                                    expand=True,
                                ),
                            ],
                        )
                    )

                    observacao = alimento.get("observacoes")

                    if observacao:
                        alimentos.append(
                            ft.Text(
                                f"Observação: {observacao}",
                                size=11,
                                color=COR_TEXTO_SUAVE,
                            )
                        )

                controles_refeicoes.append(
                    ft.Container(
                        padding=13,
                        border_radius=10,
                        bgcolor=COR_FUNDO,
                        content=ft.Column(
                            spacing=8,
                            controls=[
                                ft.Text(
                                    valor_texto(refeicao.get("nome")),
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    valor_texto(
                                        refeicao.get("horario"),
                                        "Horário não informado",
                                    ),
                                    size=11,
                                    color=COR_TEXTO_SUAVE,
                                ),
                                *(
                                    [
                                        ft.Text(
                                            refeicao.get("descricao"),
                                            size=12,
                                            color=COR_TEXTO,
                                        )
                                    ]
                                    if refeicao.get("descricao")
                                    else []
                                ),
                                *(
                                    alimentos
                                    if alimentos
                                    else [
                                        ft.Text(
                                            "Nenhum alimento informado nesta refeição.",
                                            size=11,
                                            color=COR_TEXTO_SUAVE,
                                        )
                                    ]
                                ),
                            ],
                        ),
                    )
                )

            painel_detalhes.controls.append(
                cartao_secao(
                    "Refeições e alimentos",
                    ft.Icons.FASTFOOD_OUTLINED,
                    (
                        controles_refeicoes
                        if controles_refeicoes
                        else [
                            ft.Text(
                                "Esta dieta ainda não possui refeições cadastradas.",
                                size=12,
                                color=COR_TEXTO_SUAVE,
                            )
                        ]
                    ),
                )
            )

            orientacoes = []

            orientacoes_gerais = versao.get(
                "orientacoes_gerais"
            )

            if orientacoes_gerais:
                orientacoes.append(
                    ft.Container(
                        padding=12,
                        border_radius=10,
                        bgcolor=COR_FUNDO,
                        content=ft.Text(
                            orientacoes_gerais,
                            size=12,
                            color=COR_TEXTO,
                        ),
                    )
                )

            for item in versao.get("orientacoes", []):
                orientacoes.append(
                    ft.Container(
                        padding=12,
                        border_radius=10,
                        bgcolor=COR_FUNDO,
                        content=ft.Column(
                            spacing=5,
                            controls=[
                                ft.Text(
                                    valor_texto(
                                        item.get("titulo"),
                                        "Orientação",
                                    ),
                                    size=12,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    valor_texto(
                                        item.get("conteudo"),
                                        "Sem conteúdo.",
                                    ),
                                    size=12,
                                    color=COR_TEXTO,
                                ),
                            ],
                        ),
                    )
                )

            painel_detalhes.controls.append(
                cartao_secao(
                    "Orientações da nutricionista",
                    ft.Icons.INFO_OUTLINE_ROUNDED,
                    (
                        orientacoes
                        if orientacoes
                        else [
                            ft.Text(
                                "Nenhuma orientação adicional foi cadastrada.",
                                size=12,
                                color=COR_TEXTO_SUAVE,
                            )
                        ]
                    ),
                )
            )

        except Exception as erro:
            painel_detalhes.controls.append(
                caixa_vazia(
                    ft.Icons.ERROR_OUTLINE_ROUNDED,
                    "Não foi possível abrir a dieta",
                    str(erro),
                )
            )

        page.update()

    def selecionar_dieta(e, dieta):
        estado["dieta_selecionada"] = dieta
        atualizar_lista()
        mostrar_dieta(dieta)

    def atualizar_lista():
        lista_dietas.controls.clear()

        dietas = estado["dietas"]

        if not dietas:
            lista_dietas.controls.append(
                caixa_vazia(
                    ft.Icons.MENU_BOOK_OUTLINED,
                    "Nenhuma dieta publicada",
                    "Quando sua nutricionista publicar um plano alimentar, ele aparecerá aqui.",
                )
            )
            page.update()
            return

        for dieta in dietas:
            selecionada = (
                estado["dieta_selecionada"] is not None
                and estado["dieta_selecionada"].get("versao_id")
                == dieta.get("versao_id")
            )

            lista_dietas.controls.append(
                ft.Container(
                    padding=13,
                    border_radius=12,
                    bgcolor=(
                        COR_VERDE_MENTA
                        if selecionada
                        else COR_BRANCO
                    ),
                    border=ft.border.all(
                        1.5,
                        (
                            COR_VERDE_ESCURO
                            if selecionada
                            else COR_BORDA
                        ),
                    ),
                    ink=True,
                    on_click=lambda e, item=dieta: selecionar_dieta(
                        e, item
                    ),
                    content=ft.Row(
                        spacing=10,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                width=40,
                                height=40,
                                border_radius=11,
                                bgcolor=COR_DOURADO_CLARO,
                                alignment=ft.alignment.center,
                                content=ft.Icon(
                                    ft.Icons.RESTAURANT_MENU_ROUNDED,
                                    color=COR_VERDE_ESCURO,
                                    size=21,
                                ),
                            ),
                            ft.Column(
                                spacing=3,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        valor_texto(
                                            dieta.get("nome_dieta")
                                        ),
                                        size=13,
                                        weight=ft.FontWeight.BOLD,
                                        color=COR_TEXTO,
                                    ),
                                    ft.Text(
                                        f"Versão {dieta.get('numero_versao', '—')}",
                                        size=11,
                                        color=COR_TEXTO_SUAVE,
                                    ),
                                ],
                            ),
                            ft.Icon(
                                ft.Icons.CHEVRON_RIGHT_ROUNDED,
                                color=COR_VERDE_ESCURO,
                            ),
                        ],
                    ),
                )
            )

        page.update()

    cabecalho = ft.Container(
        padding=ft.padding.only(bottom=5),
        content=ft.Row(
            spacing=11,
            controls=[
                ft.Container(
                    width=46,
                    height=46,
                    border_radius=12,
                    bgcolor=COR_VERDE_MENTA,
                    alignment=ft.alignment.center,
                    content=ft.Icon(
                        ft.Icons.RESTAURANT_MENU_ROUNDED,
                        color=COR_VERDE_ESCURO,
                        size=25,
                    ),
                ),
                ft.Column(
                    spacing=2,
                    expand=True,
                    controls=[
                        ft.Text(
                            "Minhas dietas",
                            size=23,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            "Consulte seus planos alimentares publicados.",
                            size=12,
                            color=COR_TEXTO_SUAVE,
                        ),
                    ],
                ),
            ],
        ),
    )

    cartao_lista = criar_cartao(
        padding=16,
        conteudo=ft.Column(
            spacing=12,
            controls=[
                ft.Text(
                    "Planos alimentares",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
                lista_dietas,
            ],
        ),
    )

    cartao_detalhes = criar_cartao(
        padding=16,
        conteudo=ft.Column(
            spacing=12,
            controls=[
                ft.Text(
                    "Detalhes da dieta",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
                painel_detalhes,
            ],
        ),
    )

    try:
        carregar_dietas()
        atualizar_lista()

        if estado["dietas"]:
            estado["dieta_selecionada"] = estado["dietas"][0]
            atualizar_lista()
            mostrar_dieta(estado["dietas"][0])
        else:
            painel_detalhes.controls.append(
                caixa_vazia(
                    ft.Icons.DESCRIPTION_OUTLINED,
                    "Sua dieta aparecerá aqui",
                    "Selecione um plano alimentar publicado para consultar os detalhes.",
                )
            )

    except Exception as erro:
        painel_detalhes.controls.append(
            caixa_vazia(
                ft.Icons.ERROR_OUTLINE_ROUNDED,
                "Não foi possível carregar suas dietas",
                str(erro),
            )
        )

    conteudo_principal = ft.Column(
        spacing=16,
        controls=[
            cabecalho,
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Container(
                        col={"xs": 12, "lg": 4},
                        content=cartao_lista,
                    ),
                    ft.Container(
                        col={"xs": 12, "lg": 8},
                        content=cartao_detalhes,
                    ),
                ],
            ),
        ],
    )

    return construir_layout_principal(
        page=page,
        usuario=usuario,
        aba_ativa="dietas",
        conteudo_principal=conteudo_principal,
        ao_trocar_aba=ao_trocar_aba,
        ao_sair=ao_sair,
    )


def construir_tela_dietas(
    page: ft.Page,
    usuario: dict,
    ao_trocar_aba=None,
    ao_sair=None,
):
    """
    Tela de dietas do NutriCare.

    Nutricionista:
        Gerencia dietas, versões, refeições, alimentos e orientações.

    Paciente:
        Visualiza somente as próprias dietas publicadas.
    """

    perfil = str(
        usuario.get("perfil", "")
    ).strip().lower()

    if perfil == "paciente":
        return _construir_tela_dietas_paciente(
            page,
            usuario,
            ao_trocar_aba=ao_trocar_aba,
            ao_sair=ao_sair,
        )

    if perfil != "nutricionista":
        raise PermissionError(
            "Perfil sem autorização para acessar dietas."
        )

    nutricionista_id = usuario.get("id")

    if not nutricionista_id:
        raise ValueError(
            "Não foi possível identificar a nutricionista logada."
        )

    estado = {
        "paciente_id": None,
        "dieta_id": None,
        "versao_id": None,
        "pacientes": [],
        "dietas": [],
        "dados_versao": None,
    }

    def aviso(mensagem, tipo="sucesso"):
        mostrar_aviso(page, mensagem, tipo)

    def consultar(sql, parametros=()):
        conn = conectar()
        try:
            return conn.execute(sql, parametros).fetchall()
        finally:
            conn.close()

    def consultar_um(sql, parametros=()):
        conn = conectar()
        try:
            return conn.execute(sql, parametros).fetchone()
        finally:
            conn.close()

    def valor_texto(valor, padrao="—"):
        texto = str(valor or "").strip()
        return texto if texto else padrao

    def data_formatada(valor):
        if not valor:
            return "Não informada"
        return str(valor).replace("T", " ")[:16]

    def carregar_pacientes():
        linhas = consultar(
            """
            SELECT DISTINCT p.id, p.nome
            FROM pacientes p
            INNER JOIN pacientes_nutricionistas pn
                ON pn.paciente_id = p.id
            WHERE pn.nutricionista_id = ?
              AND pn.ativo = 1
              AND p.ativo = 1
            ORDER BY p.nome COLLATE NOCASE
            """,
            (nutricionista_id,),
        )
        return [dict(linha) for linha in linhas]

    def carregar_dietas():
        sql = """
            SELECT
                d.id,
                d.paciente_id,
                d.nutricionista_id,
                d.nome,
                d.descricao,
                d.estado,
                d.versao_atual,
                d.criada_em,
                d.atualizada_em,
                p.nome AS nome_paciente
            FROM dietas d
            INNER JOIN pacientes p ON p.id = d.paciente_id
            WHERE d.nutricionista_id = ?
        """
        parametros = [nutricionista_id]

        if estado["paciente_id"]:
            sql += " AND d.paciente_id = ?"
            parametros.append(estado["paciente_id"])

        sql += " ORDER BY d.atualizada_em DESC, d.id DESC"

        linhas = consultar(sql, tuple(parametros))
        estado["dietas"] = [dict(linha) for linha in linhas]

    def carregar_versoes(dieta_id):
        linhas = consultar(
            """
            SELECT id, dieta_id, numero_versao, titulo,
                   orientacoes_gerais, observacoes, estado,
                   criada_em, publicada_em
            FROM dietas_versoes
            WHERE dieta_id = ?
            ORDER BY numero_versao DESC, id DESC
            """,
            (dieta_id,),
        )
        return [dict(linha) for linha in linhas]

    def dieta_selecionada():
        for dieta in estado["dietas"]:
            if int(dieta["id"]) == int(estado["dieta_id"] or 0):
                return dieta
        return None

    def versao_selecionada():
        if not estado["versao_id"]:
            return None
        try:
            dados = Dieta.buscar_versao_completa(estado["versao_id"])
            estado["dados_versao"] = dict(dados) if dados else None
            return estado["dados_versao"]
        except Exception as erro:
            aviso(f"Não foi possível carregar a versão: {erro}", "erro")
            return None

    def estado_badge(estado_dieta):
        nome = str(estado_dieta or "RASCUNHO").upper()
        if nome == "FINALIZADA":
            return "Finalizada", COR_SUCESSO, COR_VERDE_MENTA
        if nome == "ARQUIVADA":
            return "Arquivada", COR_TEXTO_SUAVE, "#EEEEEE"
        return "Rascunho", COR_DOURADO, COR_DOURADO_CLARO

    def caixa_vazia(icone, titulo, descricao):
        return ft.Container(
            padding=24,
            alignment=ft.alignment.center,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(icone, size=38, color=COR_TEXTO_SUAVE),
                    ft.Text(
                        titulo,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        color=COR_TEXTO,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        descricao,
                        size=12,
                        color=COR_TEXTO_SUAVE,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

    campo_busca = ft.TextField(
        hint_text="Buscar pelo nome da dieta ou paciente...",
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        border_color=COR_VERDE_ESCURO,
        focused_border_color=COR_ROSA_VIBRANTE,
        border_radius=10,
        bgcolor=COR_BRANCO,
        text_size=13,
        height=46,
    )

    filtro_paciente = ft.Dropdown(
        label="Filtrar paciente",
        hint_text="Todos os pacientes",
        options=[],
        value=None,
        border_color=COR_VERDE_ESCURO,
        focused_border_color=COR_ROSA_VIBRANTE,
        border_radius=10,
        text_size=13,
    )

    contador = ft.Text(
        "0 dietas",
        size=12,
        color=COR_TEXTO_SUAVE,
        weight=ft.FontWeight.W_600,
    )

    lista_dietas = ft.Column(spacing=9)
    painel_detalhes = ft.Column(spacing=14)

    def abrir_dialogo(dialogo):
        page.open(dialogo)

    def fechar_dialogo(dialogo):
        page.close(dialogo)

    def atualizar_lista(e=None):
        carregar_dietas()
        termo = (campo_busca.value or "").strip().casefold()
        lista_dietas.controls.clear()

        filtradas = []
        for dieta in estado["dietas"]:
            nome = str(dieta.get("nome") or "").casefold()
            paciente = str(dieta.get("nome_paciente") or "").casefold()
            if not termo or termo in nome or termo in paciente:
                filtradas.append(dieta)

        contador.value = f"{len(filtradas)} dieta(s)"

        if not filtradas:
            lista_dietas.controls.append(
                caixa_vazia(
                    ft.Icons.MENU_BOOK_OUTLINED,
                    "Nenhuma dieta encontrada",
                    "Cadastre uma nova dieta ou altere os filtros.",
                )
            )
        else:
            for dieta in filtradas:
                selecionada = (
                    int(estado["dieta_id"] or 0) == int(dieta["id"])
                )
                rotulo, cor, fundo = estado_badge(dieta.get("estado"))

                def selecionar(e, item=dieta):
                    estado["dieta_id"] = int(item["id"])
                    versoes = carregar_versoes(item["id"])
                    estado["versao_id"] = (
                        int(versoes[0]["id"]) if versoes else None
                    )
                    atualizar_lista()
                    atualizar_detalhes()

                lista_dietas.controls.append(
                    ft.Container(
                        padding=13,
                        border_radius=12,
                        bgcolor=COR_VERDE_MENTA if selecionada else COR_BRANCO,
                        border=ft.border.all(
                            1.5,
                            COR_VERDE_ESCURO if selecionada else COR_BORDA,
                        ),
                        ink=True,
                        on_click=selecionar,
                        content=ft.Row(
                            spacing=10,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Container(
                                    width=40,
                                    height=40,
                                    border_radius=11,
                                    bgcolor=COR_DOURADO_CLARO,
                                    alignment=ft.alignment.center,
                                    content=ft.Icon(
                                        ft.Icons.RESTAURANT_MENU_ROUNDED,
                                        color=COR_VERDE_ESCURO,
                                        size=21,
                                    ),
                                ),
                                ft.Column(
                                    spacing=3,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            valor_texto(dieta.get("nome")),
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                            color=COR_TEXTO,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Text(
                                            f"Paciente: {valor_texto(dieta.get('nome_paciente'))}",
                                            size=11,
                                            color=COR_TEXTO_SUAVE,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                    ],
                                ),
                                ft.Container(
                                    padding=ft.padding.symmetric(
                                        horizontal=8, vertical=5
                                    ),
                                    border_radius=18,
                                    bgcolor=fundo,
                                    content=ft.Text(
                                        rotulo,
                                        size=10,
                                        weight=ft.FontWeight.BOLD,
                                        color=cor,
                                    ),
                                ),
                            ],
                        ),
                    )
                )

        page.update()

    def cartao_secao(titulo, icone, controles):
        return criar_cartao(
            padding=16,
            conteudo=ft.Column(
                spacing=11,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(icone, color=COR_VERDE_ESCURO, size=21),
                            ft.Text(
                                titulo,
                                size=15,
                                weight=ft.FontWeight.BOLD,
                                color=COR_VERDE_ESCURO,
                            ),
                        ],
                    ),
                    *controles,
                ],
            ),
        )

    def atualizar_detalhes(e=None):
        painel_detalhes.controls.clear()
        dieta = dieta_selecionada()

        if not dieta:
            painel_detalhes.controls.append(
                caixa_vazia(
                    ft.Icons.DESCRIPTION_OUTLINED,
                    "Selecione uma dieta",
                    "Os dados, refeições e orientações aparecerão aqui.",
                )
            )
            page.update()
            return

        versoes = carregar_versoes(dieta["id"])
        versao = versao_selecionada() if estado["versao_id"] else None

        if not versao and versoes:
            estado["versao_id"] = int(versoes[0]["id"])
            versao = versao_selecionada()

        rotulo, cor, fundo = estado_badge(
            versao.get("estado") if versao else dieta.get("estado")
        )

        bloqueada = (
            not versao
            or versao.get("estado") == "FINALIZADA"
            or dieta.get("estado") == "ARQUIVADA"
        )

        opcoes_versao = [
            ft.dropdown.Option(
                key=str(item["id"]),
                text=f"Versão {item['numero_versao']} - {item['estado'].title()}",
            )
            for item in versoes
        ]

        seletor_versao = ft.Dropdown(
            label="Versão",
            value=str(estado["versao_id"]) if estado["versao_id"] else None,
            options=opcoes_versao,
            border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
            border_radius=10,
            text_size=12,
            expand=True,
            on_change=selecionar_versao,
        )

        painel_detalhes.controls.append(
            cartao_secao(
                "Informações da dieta",
                ft.Icons.RESTAURANT_MENU_ROUNDED,
                [
                    ft.Text(
                        dieta["nome"],
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=COR_TEXTO,
                    ),
                    ft.Text(
                        f"Paciente: {valor_texto(dieta.get('nome_paciente'))}",
                        size=12,
                        color=COR_TEXTO_SUAVE,
                    ),
                    ft.Text(
                        valor_texto(
                            dieta.get("descricao"),
                            "Nenhuma descrição informada.",
                        ),
                        size=13,
                        color=COR_TEXTO,
                    ),
                    ft.Row(
                        controls=[
                            ft.Container(
                                padding=ft.padding.symmetric(
                                    horizontal=10, vertical=6
                                ),
                                border_radius=18,
                                bgcolor=fundo,
                                content=ft.Text(
                                    rotulo,
                                    size=11,
                                    color=cor,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                            ft.Text(
                                f"Criada em {data_formatada(dieta.get('criada_em'))}",
                                size=11,
                                color=COR_TEXTO_SUAVE,
                            ),
                        ],
                        wrap=True,
                    ),
                    ft.Row(
                        controls=[
                            seletor_versao,
                            criar_botao_primario(
                                "Nova versão",
                                lambda e: criar_versao(),
                                ft.Icons.ADD_ROUNDED,
                            ),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
            )
        )

        if not versao:
            painel_detalhes.controls.append(
                caixa_vazia(
                    ft.Icons.LAYERS_OUTLINED,
                    "Versão não encontrada",
                    "Esta dieta ainda não possui uma versão cadastrada.",
                )
            )
            page.update()
            return

        controles_refeicoes = []
        refeicoes = versao.get("refeicoes", [])

        for refeicao in refeicoes:
            controles_alimentos = []
            for alimento in refeicao.get("alimentos", []):
                quantidade = alimento.get("quantidade")
                unidade = alimento.get("unidade")
                medida = alimento.get("medida_caseira")
                complemento = " ".join(
                    str(v) for v in (quantidade, unidade)
                    if v not in (None, "")
                )
                if medida:
                    complemento = (
                        f"{complemento} ({medida})"
                        if complemento else str(medida)
                    )

                linha = valor_texto(alimento.get("nome"))
                if complemento:
                    linha += f" — {complemento}"

                controles_alimentos.append(
                    ft.Row(
                        spacing=7,
                        controls=[
                            ft.Icon(
                                ft.Icons.CIRCLE,
                                size=7,
                                color=COR_DOURADO,
                            ),
                            ft.Text(
                                linha,
                                size=12,
                                color=COR_TEXTO,
                                expand=True,
                            ),
                        ],
                    )
                )

            controles_refeicoes.append(
                ft.Container(
                    padding=12,
                    border_radius=10,
                    bgcolor=COR_FUNDO,
                    content=ft.Column(
                        spacing=7,
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Column(
                                        spacing=2,
                                        expand=True,
                                        controls=[
                                            ft.Text(
                                                valor_texto(refeicao.get("nome")),
                                                size=14,
                                                weight=ft.FontWeight.BOLD,
                                                color=COR_VERDE_ESCURO,
                                            ),
                                            ft.Text(
                                                valor_texto(
                                                    refeicao.get("horario"),
                                                    "Horário não informado",
                                                ),
                                                size=11,
                                                color=COR_TEXTO_SUAVE,
                                            ),
                                        ],
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                                        icon_color=COR_VERDE_ESCURO,
                                        tooltip="Adicionar alimento",
                                        disabled=bloqueada,
                                        on_click=lambda e, r=refeicao: dialogo_alimento(r),
                                    ),
                                ],
                            ),
                            ft.Text(
                                refeicao.get("descricao") or "",
                                size=12,
                                color=COR_TEXTO_SUAVE,
                            ) if refeicao.get("descricao") else ft.Container(),
                            *(
                                controles_alimentos
                                if controles_alimentos
                                else [
                                    ft.Text(
                                        "Nenhum alimento cadastrado.",
                                        size=11,
                                        color=COR_TEXTO_SUAVE,
                                    )
                                ]
                            ),
                        ],
                    ),
                )
            )

        botoes_refeicao = []
        if not bloqueada:
            botoes_refeicao.append(
                criar_botao_primario(
                    "Adicionar refeição",
                    lambda e: dialogo_refeicao(),
                    ft.Icons.ADD_ROUNDED,
                )
            )

        painel_detalhes.controls.append(
            cartao_secao(
                "Refeições e alimentos",
                ft.Icons.FASTFOOD_OUTLINED,
                (
                    controles_refeicoes
                    if controles_refeicoes
                    else [
                        ft.Text(
                            "Nenhuma refeição cadastrada nesta versão.",
                            size=12,
                            color=COR_TEXTO_SUAVE,
                        )
                    ]
                ) + botoes_refeicao,
            )
        )

        orientacoes = versao.get("orientacoes", [])
        controles_orientacoes = [
            ft.Container(
                padding=11,
                border_radius=9,
                bgcolor=COR_FUNDO,
                content=ft.Column(
                    spacing=4,
                    controls=[
                        ft.Text(
                            valor_texto(item.get("titulo"), "Orientação"),
                            size=12,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        ft.Text(
                            item.get("conteudo") or "",
                            size=12,
                            color=COR_TEXTO,
                        ),
                    ],
                ),
            )
            for item in orientacoes
        ]

        if not controles_orientacoes:
            controles_orientacoes.append(
                ft.Text(
                    "Nenhuma orientação extra cadastrada.",
                    size=12,
                    color=COR_TEXTO_SUAVE,
                )
            )

        if not bloqueada:
            controles_orientacoes.append(
                criar_botao_primario(
                    "Adicionar orientação",
                    lambda e: dialogo_orientacao(),
                    ft.Icons.ADD_ROUNDED,
                )
            )

        painel_detalhes.controls.append(
            cartao_secao(
                "Orientações gerais",
                ft.Icons.INFO_OUTLINE_ROUNDED,
                [
                    ft.Text(
                        valor_texto(
                            versao.get("orientacoes_gerais"),
                            "Nenhuma orientação geral informada.",
                        ),
                        size=12,
                        color=COR_TEXTO,
                    ),
                    *controles_orientacoes,
                ],
            )
        )

        acoes = []
        if not bloqueada:
            acoes.append(
                criar_botao_destaque(
                    "Finalizar e publicar versão",
                    lambda e: confirmar_finalizacao(
                        dieta["id"], versao["id"]
                    ),
                    ft.Icons.PUBLISH_ROUNDED,
                )
            )
        else:
            acoes.append(
                ft.Text(
                    "Esta versão está finalizada e não pode ser alterada. "
                    "Crie uma nova versão para fazer mudanças.",
                    size=12,
                    color=COR_SUCESSO,
                )
            )

        acoes.append(
            criar_botao_primario(
                "Ver histórico de versões",
                lambda e: abrir_historico(dieta["id"]),
                ft.Icons.HISTORY_ROUNDED,
            )
        )

        painel_detalhes.controls.append(
            cartao_secao(
                "Ações",
                ft.Icons.TASK_ALT_ROUNDED,
                acoes,
            )
        )

        page.update()

    def selecionar_versao(e):
        if not e.control.value:
            return
        estado["versao_id"] = int(e.control.value)
        atualizar_detalhes()

    def dialogo_nova_dieta(e=None):
        if not estado["pacientes"]:
            aviso(
                "Não há pacientes vinculados à sua conta para cadastrar uma dieta.",
                "erro",
            )
            return

        paciente = ft.Dropdown(
            label="Paciente",
            options=[
                ft.dropdown.Option(
                    key=str(item["id"]),
                    text=item["nome"],
                )
                for item in estado["pacientes"]
            ],
            value=(
                str(estado["paciente_id"])
                if estado["paciente_id"] else None
            ),
            border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
            border_radius=10,
        )

        nome = criar_campo_texto(
            "Nome da dieta",
            "Ex.: Plano alimentar para ganho de massa",
            icone=ft.Icons.RESTAURANT_MENU_ROUNDED,
        )
        descricao = criar_campo_texto(
            "Descrição",
            "Objetivo ou descrição do plano alimentar",
            multilinha=True,
        )
        orientacoes = criar_campo_texto(
            "Orientações gerais da primeira versão",
            "Ex.: beber água ao longo do dia",
            multilinha=True,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Cadastrar nova dieta",
                color=COR_VERDE_ESCURO,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=460,
                content=ft.Column(
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=12,
                    controls=[paciente, nome, descricao, orientacoes],
                ),
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                ),
                criar_botao_destaque(
                    "Cadastrar dieta",
                    lambda e: salvar_nova_dieta(
                        dialogo, paciente, nome, descricao, orientacoes
                    ),
                    ft.Icons.SAVE_OUTLINED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        abrir_dialogo(dialogo)

    def salvar_nova_dieta(dialogo, paciente, nome, descricao, orientacoes):
        try:
            if not paciente.value:
                raise ValueError("Selecione um paciente.")
            if not (nome.value or "").strip():
                raise ValueError("Informe o nome da dieta.")

            resultado = Dieta.cadastrar(
                paciente_id=int(paciente.value),
                nutricionista_id=nutricionista_id,
                nome=nome.value,
                descricao=descricao.value,
                orientacoes_gerais=orientacoes.value,
            )

            estado["paciente_id"] = int(paciente.value)
            estado["dieta_id"] = int(resultado["dieta_id"])
            estado["versao_id"] = int(resultado["versao_id"])

            fechar_dialogo(dialogo)
            atualizar_lista()
            atualizar_detalhes()
            aviso("Dieta cadastrada. Agora adicione as refeições e os alimentos.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def criar_versao():
        dieta = dieta_selecionada()
        if not dieta:
            return

        try:
            resultado = Dieta.criar_nova_versao(
                dieta_id=dieta["id"],
                nutricionista_id=nutricionista_id,
            )
            estado["versao_id"] = int(resultado["versao_id"])
            atualizar_lista()
            atualizar_detalhes()
            aviso("Nova versão criada em rascunho.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def dialogo_refeicao():
        nome = criar_campo_texto(
            "Nome da refeição",
            "Ex.: Café da manhã",
            icone=ft.Icons.RESTAURANT_OUTLINED,
        )
        horario = criar_campo_texto(
            "Horário",
            "Ex.: 07:30",
            icone=ft.Icons.ACCESS_TIME_ROUNDED,
        )
        descricao = criar_campo_texto(
            "Descrição (opcional)",
            multilinha=True,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Adicionar refeição"),
            content=ft.Container(
                width=420,
                content=ft.Column(
                    tight=True,
                    spacing=11,
                    controls=[nome, horario, descricao],
                ),
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                ),
                criar_botao_destaque(
                    "Salvar refeição",
                    lambda e: salvar_refeicao(
                        dialogo, nome, horario, descricao
                    ),
                    ft.Icons.SAVE_OUTLINED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        abrir_dialogo(dialogo)

    def salvar_refeicao(dialogo, nome, horario, descricao):
        versao_id = estado["versao_id"]
        if not versao_id:
            return
        try:
            ordem = len(
                (estado["dados_versao"] or {}).get("refeicoes", [])
            )
            Dieta.adicionar_refeicao(
                versao_id=versao_id,
                nutricionista_id=nutricionista_id,
                nome=nome.value,
                horario=horario.value,
                descricao=descricao.value,
                ordem=ordem,
            )
            fechar_dialogo(dialogo)
            atualizar_detalhes()
            aviso("Refeição adicionada.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def dialogo_alimento(refeicao):
        nome = criar_campo_texto(
            "Nome do alimento",
            "Ex.: Arroz integral",
            icone=ft.Icons.ECO_OUTLINED,
        )
        quantidade = criar_campo_texto(
            "Quantidade",
            "Ex.: 100",
        )
        unidade = criar_campo_texto(
            "Unidade",
            "Ex.: g, ml, unidade",
        )
        medida = criar_campo_texto(
            "Medida caseira",
            "Ex.: 3 colheres de sopa",
        )
        observacoes = criar_campo_texto(
            "Observações (opcional)",
            multilinha=True,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Adicionar alimento"),
            content=ft.Container(
                width=440,
                content=ft.Column(
                    tight=True,
                    scroll=ft.ScrollMode.AUTO,
                    spacing=9,
                    controls=[
                        nome,
                        quantidade,
                        unidade,
                        medida,
                        observacoes,
                    ],
                ),
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                ),
                criar_botao_destaque(
                    "Salvar alimento",
                    lambda e: salvar_alimento(
                        dialogo,
                        refeicao,
                        nome,
                        quantidade,
                        unidade,
                        medida,
                        observacoes,
                    ),
                    ft.Icons.SAVE_OUTLINED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        abrir_dialogo(dialogo)

    def salvar_alimento(
        dialogo,
        refeicao,
        nome,
        quantidade,
        unidade,
        medida,
        observacoes,
    ):
        try:
            alimentos = refeicao.get("alimentos", [])
            Dieta.adicionar_alimento(
                refeicao_id=refeicao["id"],
                nutricionista_id=nutricionista_id,
                nome=nome.value,
                quantidade=quantidade.value,
                unidade=unidade.value,
                medida_caseira=medida.value,
                observacoes=observacoes.value,
                ordem=len(alimentos),
            )
            fechar_dialogo(dialogo)
            atualizar_detalhes()
            aviso("Alimento adicionado.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def dialogo_orientacao():
        titulo = criar_campo_texto(
            "Título (opcional)",
            "Ex.: Hidratação",
        )
        conteudo = criar_campo_texto(
            "Orientação",
            "Escreva a orientação para o paciente",
            multilinha=True,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Adicionar orientação"),
            content=ft.Container(
                width=420,
                content=ft.Column(
                    tight=True,
                    spacing=11,
                    controls=[titulo, conteudo],
                ),
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                ),
                criar_botao_destaque(
                    "Salvar orientação",
                    lambda e: salvar_orientacao(
                        dialogo, titulo, conteudo
                    ),
                    ft.Icons.SAVE_OUTLINED,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        abrir_dialogo(dialogo)

    def salvar_orientacao(dialogo, titulo, conteudo):
        versao_id = estado["versao_id"]
        if not versao_id:
            return
        try:
            atuais = (estado["dados_versao"] or {}).get("orientacoes", [])
            Dieta.adicionar_orientacao(
                versao_id=versao_id,
                nutricionista_id=nutricionista_id,
                conteudo=conteudo.value,
                titulo=titulo.value,
                ordem=len(atuais),
            )
            fechar_dialogo(dialogo)
            atualizar_detalhes()
            aviso("Orientação adicionada.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def confirmar_finalizacao(dieta_id, versao_id):
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Finalizar versão"),
            content=ft.Text(
                "Depois de finalizada, esta versão não poderá mais ser editada. "
                "O paciente poderá visualizá-la na área dele. Deseja continuar?"
            ),
            actions=[
                ft.TextButton(
                    "Cancelar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                ),
                criar_botao_destaque(
                    "Finalizar versão",
                    lambda e: finalizar_versao(dialogo, versao_id),
                    ft.Icons.CHECK_CIRCLE_OUTLINE,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        abrir_dialogo(dialogo)

    def finalizar_versao(dialogo, versao_id):
        try:
            Dieta.finalizar_versao(
                versao_id=versao_id,
                nutricionista_id=nutricionista_id,
            )
            fechar_dialogo(dialogo)
            atualizar_lista()
            atualizar_detalhes()
            aviso("Versão finalizada com sucesso.")
        except Exception as erro:
            aviso(str(erro), "erro")

    def abrir_historico(dieta_id):
        versoes = carregar_versoes(dieta_id)
        controles = []

        for item in versoes:
            rotulo, cor, fundo = estado_badge(item.get("estado"))
            controles.append(
                ft.Container(
                    padding=11,
                    border_radius=10,
                    bgcolor=COR_FUNDO,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=3,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        f"Versão {item.get('numero_versao')}: "
                                        f"{valor_texto(item.get('titulo'))}",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color=COR_TEXTO,
                                    ),
                                    ft.Text(
                                        f"Criada em {data_formatada(item.get('criada_em'))}",
                                        size=10,
                                        color=COR_TEXTO_SUAVE,
                                    ),
                                ],
                            ),
                            ft.Container(
                                padding=ft.padding.symmetric(
                                    horizontal=8, vertical=5
                                ),
                                border_radius=18,
                                bgcolor=fundo,
                                content=ft.Text(
                                    rotulo,
                                    size=10,
                                    color=cor,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                        ],
                    ),
                )
            )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Histórico de versões"),
            content=ft.Container(
                width=440,
                height=300,
                content=ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=8,
                    controls=controles or [
                        ft.Text(
                            "Nenhuma versão encontrada.",
                            color=COR_TEXTO_SUAVE,
                        )
                    ],
                ),
            ),
            actions=[
                ft.TextButton(
                    "Fechar",
                    on_click=lambda e: fechar_dialogo(dialogo),
                )
            ],
        )
        abrir_dialogo(dialogo)

    def filtrar_paciente(e):
        estado["paciente_id"] = (
            int(e.control.value) if e.control.value else None
        )
        estado["dieta_id"] = None
        estado["versao_id"] = None
        atualizar_lista()
        atualizar_detalhes()

    campo_busca.on_change = atualizar_lista
    filtro_paciente.on_change = filtrar_paciente

    cabecalho = ft.ResponsiveRow(
        spacing=12,
        run_spacing=10,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                col={"xs": 12, "md": 7},
                content=ft.Row(
                    spacing=11,
                    controls=[
                        ft.Container(
                            width=46,
                            height=46,
                            border_radius=12,
                            bgcolor=COR_VERDE_MENTA,
                            alignment=ft.alignment.center,
                            content=ft.Icon(
                                ft.Icons.RESTAURANT_MENU_ROUNDED,
                                color=COR_VERDE_ESCURO,
                                size=25,
                            ),
                        ),
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(
                                    "Dietas",
                                    size=23,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Crie e organize os planos alimentares.",
                                    size=12,
                                    color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                    ],
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 5},
                alignment=ft.alignment.center_right,
                content=criar_botao_destaque(
                    "Nova dieta",
                    dialogo_nova_dieta,
                    ft.Icons.ADD_ROUNDED,
                ),
            ),
        ],
    )

    filtros = ft.ResponsiveRow(
        spacing=12,
        run_spacing=9,
        controls=[
            ft.Container(
                col={"xs": 12, "md": 7},
                content=campo_busca,
            ),
            ft.Container(
                col={"xs": 12, "md": 5},
                content=filtro_paciente,
            ),
        ],
    )

    cartao_lista = criar_cartao(
        padding=16,
        conteudo=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            "Dietas cadastradas",
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color=COR_VERDE_ESCURO,
                        ),
                        contador,
                    ],
                ),
                lista_dietas,
            ],
        ),
    )

    cartao_detalhes = criar_cartao(
        padding=16,
        conteudo=ft.Column(
            spacing=12,
            controls=[
                ft.Text(
                    "Detalhes da dieta",
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    color=COR_VERDE_ESCURO,
                ),
                painel_detalhes,
            ],
        ),
    )

    try:
        estado["pacientes"] = carregar_pacientes()
        filtro_paciente.options = [
            ft.dropdown.Option(
                key=str(item["id"]),
                text=item["nome"],
            )
            for item in estado["pacientes"]
        ]
        atualizar_lista()
        atualizar_detalhes()
    except Exception as erro:
        aviso(f"Não foi possível carregar a tela de dietas: {erro}", "erro")

    conteudo_principal = ft.Column(
        spacing=16,
        controls=[
            cabecalho,
            filtros,
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Container(
                        col={"xs": 12, "lg": 4},
                        content=cartao_lista,
                    ),
                    ft.Container(
                        col={"xs": 12, "lg": 8},
                        content=cartao_detalhes,
                    ),
                ],
            ),
        ],
    )

    return construir_layout_principal(
        page=page,
        usuario=usuario,
        aba_ativa="dietas",
        conteudo_principal=conteudo_principal,
        ao_trocar_aba=ao_trocar_aba,
        ao_sair=ao_sair,
    )