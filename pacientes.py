import flet as ft
from datetime import datetime

from database import conectar, transacao
from services.seguranca import Seguranca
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
    criar_botao_primario,
    criar_botao_destaque,
    criar_campo_texto,
    mostrar_aviso,
)


def construir_tela_pacientes(page: ft.Page, usuario: dict, ao_trocar_aba=None):
    nutricionista_id = usuario.get("id")
    if not nutricionista_id:
        raise ValueError("Não foi possível identificar a nutricionista logada.")

    paciente_selecionado = {"id": None}
    pacientes_carregados = []

    def avisar(texto, tipo="sucesso"):
        mostrar_aviso(page, texto, tipo)

    def obter_iniciais(nome):
        if not nome:
            return "?"
        partes = [parte for parte in nome.strip().split() if parte]
        if len(partes) == 1:
            return partes[0][:2].upper()
        return (partes[0][0] + partes[-1][0]).upper()

    def formatar_idade(data_nascimento):
        if not data_nascimento:
            return "Não informada"
        try:
            nascimento = datetime.strptime(str(data_nascimento), "%Y-%m-%d").date()
            hoje = datetime.today().date()
            idade = hoje.year - nascimento.year
            if (hoje.month, hoje.day) < (nascimento.month, nascimento.day):
                idade -= 1
            if idade < 0:
                return "Não informada"
            return f"{idade} anos"
        except (ValueError, TypeError):
            return "Não informada"

    def formatar_data_cadastro(criado_em):
        if not criado_em:
            return datetime.now().strftime("%d/%m/%Y")
        try:
            data_texto = str(criado_em).split(" ")[0]
            return datetime.strptime(data_texto, "%Y-%m-%d").strftime("%d/%m/%Y")
        except ValueError:
            return str(criado_em)

    def obter_pacientes(termo=""):
        conn = conectar()
        try:
            sql = """
                SELECT
                    p.id, p.nome, p.data_nascimento, p.sexo,
                    p.telefone, p.email, p.observacoes, p.ativo, p.criado_em,
                    p.usuario_id, u.ativo AS acesso_ativo
                FROM pacientes AS p
                LEFT JOIN usuarios AS u ON u.id = p.usuario_id
                INNER JOIN pacientes_nutricionistas AS pn
                    ON pn.paciente_id = p.id
                WHERE pn.nutricionista_id = ?
                  AND pn.ativo = 1
                  AND p.ativo = 1
            """
            parametros = [nutricionista_id]

            termo = (termo or "").strip()
            if termo:
                sql += """
                    AND (
                        p.nome LIKE ?
                        OR COALESCE(p.email, '') LIKE ?
                        OR COALESCE(p.telefone, '') LIKE ?
                    )
                """
                busca = f"%{termo}%"
                parametros.extend([busca, busca, busca])

            sql += " ORDER BY p.nome COLLATE NOCASE"
            return [dict(linha) for linha in conn.execute(sql, parametros).fetchall()]
        finally:
            conn.close()

    def obter_paciente(paciente_id):
        conn = conectar()
        try:
            linha = conn.execute(
                """
                SELECT
                    p.id, p.nome, p.data_nascimento, p.sexo,
                    p.telefone, p.email, p.observacoes, p.ativo, p.criado_em,
                    p.usuario_id, u.ativo AS acesso_ativo
                FROM pacientes AS p
                LEFT JOIN usuarios AS u ON u.id = p.usuario_id
                INNER JOIN pacientes_nutricionistas AS pn
                    ON pn.paciente_id = p.id
                WHERE p.id = ?
                  AND pn.nutricionista_id = ?
                  AND pn.ativo = 1
                  AND p.ativo = 1
                LIMIT 1
                """,
                (paciente_id, nutricionista_id),
            ).fetchone()
            return dict(linha) if linha else None
        finally:
            conn.close()

    def criar_linha_detalhe(icone, rotulo, valor):
        return ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(icone, color=COR_VERDE_ESCURO, size=18),
                ft.Container(
                    width=88,
                    content=ft.Text(
                        rotulo, size=13, weight=ft.FontWeight.BOLD, color=COR_TEXTO
                    ),
                ),
                ft.Text(
                    str(valor), size=13, color=COR_TEXTO, expand=True,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ],
        )

    # Elementos da ficha e da lista são criados antes das funções que os atualizam.
    corpo_ficha = ft.Column(
        spacing=14,
        controls=[
            ft.Container(
                padding=30,
                alignment=ft.alignment.center,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Icon(
                            ft.Icons.PERSON_PIN_OUTLINED,
                            size=42,
                            color=COR_TEXTO_SUAVE,
                        ),
                        ft.Text(
                            "Selecione um paciente na lista para visualizar sua ficha.",
                            color=COR_TEXTO_SUAVE,
                            size=13,
                            text_align=ft.TextAlign.CENTER,
                        ),
                    ],
                ),
            )
        ],
    )

    texto_contador = ft.Text(
        "0 pacientes", color=COR_TEXTO, size=13, weight=ft.FontWeight.W_600
    )
    lista_visual = ft.Column(spacing=4)
    cabecalho_tabela = ft.Container(
        bgcolor="#E6F0EA",
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        border_radius=8,
        content=ft.Row(
            controls=[
                ft.Text("Nome", size=12, weight=ft.FontWeight.BOLD, color=COR_TEXTO, expand=5),
                ft.Text("Idade", size=12, weight=ft.FontWeight.BOLD, color=COR_TEXTO, expand=2),
                ft.Text("Telefone", size=12, weight=ft.FontWeight.BOLD, color=COR_TEXTO, expand=3),
                ft.Text(
                    "Ações", size=12, weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                    width=76, text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
    )

    campo_pesquisa = ft.TextField(
        hint_text="Buscar por nome, telefone ou e-mail...",
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        border_color="#DCD7CC",
        focused_border_color=COR_VERDE_ESCURO,
        border_radius=12,
        bgcolor=COR_BRANCO,
        height=46,
        text_size=14,
        content_padding=ft.padding.symmetric(horizontal=14, vertical=10),
    )

    def abrir_criar_acesso(e=None):
        paciente_id = paciente_selecionado["id"]
        paciente = obter_paciente(paciente_id) if paciente_id else None
        if not paciente:
            avisar("Selecione um paciente válido.", "erro")
            return
        if paciente.get("usuario_id"):
            avisar("Este paciente já possui uma conta de acesso.", "info")
            return

        email_acesso = criar_campo_texto(
            "E-mail de acesso *", valor_inicial=paciente.get("email") or "",
            icone=ft.Icons.EMAIL,
        )
        senha = ft.TextField(
            label="Senha inicial *", password=True, can_reveal_password=True,
            border_radius=10, border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
        )
        confirmar_senha = ft.TextField(
            label="Confirmar senha *", password=True, can_reveal_password=True,
            border_radius=10, border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
        )
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Criar acesso do paciente", color=COR_VERDE_ESCURO,
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=460,
                content=ft.Column(
                    tight=True, spacing=12, scroll=ft.ScrollMode.AUTO,
                    controls=[
                        ft.Text(
                            f"Crie as credenciais para {paciente['nome']}.",
                            size=13, color=COR_TEXTO_SUAVE,
                        ),
                        email_acesso, senha, confirmar_senha,
                        ft.Text(
                            "A senha deve ter pelo menos 8 caracteres.",
                            size=11, color=COR_TEXTO_SUAVE,
                        ),
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.close(dialogo)),
                criar_botao_primario(
                    "Criar acesso",
                    lambda e: salvar_acesso(
                        dialogo, paciente_id, email_acesso, senha, confirmar_senha
                    ),
                    ft.Icons.LOCK_OPEN_ROUNDED,
                ),
            ],
        )
        page.open(dialogo)

    def salvar_acesso(dialogo, paciente_id, campo_email, campo_senha, campo_confirmacao):
        email_informado = (campo_email.value or "").strip()
        senha_plana = campo_senha.value or ""
        confirmacao = campo_confirmacao.value or ""

        try:
            email_acesso = Seguranca.normalizar_email(email_informado)
        except ValueError as erro:
            avisar(str(erro), "erro")
            return
        if senha_plana != confirmacao:
            avisar("As senhas não conferem.", "erro")
            return

        try:
            senha_hash = Seguranca.gerar_hash_senha(senha_plana)
            with transacao() as conn:
                paciente = conn.execute(
                    """
                    SELECT p.id, p.nome, p.usuario_id
                    FROM pacientes AS p
                    INNER JOIN pacientes_nutricionistas AS pn
                        ON pn.paciente_id = p.id
                    WHERE p.id = ?
                      AND p.ativo = 1
                      AND pn.nutricionista_id = ?
                      AND pn.ativo = 1
                    LIMIT 1
                    """,
                    (paciente_id, nutricionista_id),
                ).fetchone()
                if not paciente:
                    raise ValueError("Paciente não encontrado ou sem vínculo ativo.")
                if paciente["usuario_id"]:
                    raise ValueError("Este paciente já possui uma conta de acesso.")

                cursor = conn.execute(
                    """
                    INSERT INTO usuarios (nome, email, senha_hash, perfil, ativo)
                    VALUES (?, ?, ?, 'paciente', 1)
                    """,
                    (paciente["nome"], email_acesso, senha_hash),
                )
                usuario_id = cursor.lastrowid
                atualizado = conn.execute(
                    """
                    UPDATE pacientes
                    SET usuario_id = ?, email = ?
                    WHERE id = ? AND usuario_id IS NULL
                    """,
                    (usuario_id, email_acesso, paciente_id),
                )
                if atualizado.rowcount != 1:
                    raise ValueError("Não foi possível vincular a conta à ficha do paciente.")

            page.close(dialogo)
            selecionar_paciente(paciente_id)
            atualizar_lista(campo_pesquisa.value or "")
            avisar("Acesso criado e vinculado ao paciente com sucesso!")
        except Exception as erro:
            mensagem = str(erro)
            if "UNIQUE constraint failed: usuarios.email" in mensagem:
                mensagem = "Este e-mail já está sendo utilizado por outra conta."
            avisar(f"Não foi possível criar o acesso: {mensagem}", "erro")

    def selecionar_paciente(paciente_id, abrir_modal_edicao=False):
        paciente = obter_paciente(paciente_id)
        if not paciente:
            avisar("Paciente não encontrado.", "erro")
            return

        paciente_selecionado["id"] = paciente_id
        iniciais = obter_iniciais(paciente.get("nome"))
        data_cadastro = formatar_data_cadastro(paciente.get("criado_em"))

        corpo_ficha.controls = [
            ft.Row(
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=76, height=76, border_radius=38,
                        bgcolor=COR_VERDE_ESCURO,
                        alignment=ft.alignment.center,
                        content=ft.Text(
                            iniciais, size=26, weight=ft.FontWeight.BOLD, color=COR_BRANCO
                        ),
                    ),
                    ft.Column(
                        spacing=4, expand=True,
                        controls=[
                            ft.Text(
                                paciente["nome"], size=20,
                                weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                            ),
                            ft.Text(
                                f"Paciente desde: {data_cadastro}",
                                size=12, color=COR_TEXTO_SUAVE,
                            ),
                            ft.Container(
                                bgcolor="#DDF0E3",
                                padding=ft.padding.symmetric(horizontal=10, vertical=3),
                                border_radius=12,
                                content=ft.Row(
                                    tight=True,
                                    spacing=4,
                                    controls=[
                                        ft.Icon(
                                            ft.Icons.CHECK_CIRCLE_ROUNDED,
                                            color=COR_VERDE_ESCURO, size=14,
                                        ),
                                        ft.Text(
                                            "Ativo", size=11,
                                            weight=ft.FontWeight.BOLD,
                                            color=COR_VERDE_ESCURO,
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
            ft.Divider(color="#EFECE4", height=6),
            criar_linha_detalhe(
                ft.Icons.CALENDAR_TODAY_ROUNDED, "Idade:",
                formatar_idade(paciente.get("data_nascimento")),
            ),
            criar_linha_detalhe(
                ft.Icons.TRANSGENDER_ROUNDED, "Sexo",
                paciente.get("sexo") or "Não informado",
            ),
            criar_linha_detalhe(
                ft.Icons.PHONE_ROUNDED, "Telefone",
                paciente.get("telefone") or "Não informado",
            ),
            criar_linha_detalhe(
                ft.Icons.EMAIL_ROUNDED, "E-mail",
                paciente.get("email") or "Não informado",
            ),
            ft.Row(
                spacing=8,
                controls=[
                    ft.Icon(ft.Icons.DESCRIPTION_ROUNDED, color=COR_VERDE_ESCURO, size=18),
                    ft.Text(
                        "Observações", size=13,
                        weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                    ),
                ],
            ),
            ft.Container(
                width=float("inf"),
                padding=14,
                border_radius=10,
                bgcolor=COR_VERDE_MENTA,
                border=ft.border.all(1, "#CFE4D7"),
                content=ft.Text(
                    paciente.get("observacoes") or "Nenhuma observação registrada.",
                    size=13, color=COR_TEXTO,
                ),
            ),
            ft.Container(
                width=float("inf"),
                padding=12,
                border_radius=10,
                bgcolor="#F4F7F4",
                border=ft.border.all(1, "#DCE6DE"),
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(ft.Icons.LOCK_OUTLINE, color=COR_VERDE_ESCURO, size=18),
                                ft.Text("Acesso ao aplicativo", size=13, weight=ft.FontWeight.BOLD, color=COR_TEXTO),
                            ],
                        ),
                        ft.Text(
                            ("Conta ativa" if paciente.get("usuario_id") and paciente.get("acesso_ativo") == 1
                             else "Conta bloqueada" if paciente.get("usuario_id")
                             else "Este paciente ainda não possui acesso."),
                            size=12, color=COR_TEXTO_SUAVE,
                        ),
                    ] + ([
                        ft.Container(
                            height=42, border_radius=10, bgcolor=COR_VERDE_ESCURO,
                            ink=True, on_click=abrir_criar_acesso,
                            alignment=ft.alignment.center,
                            content=ft.Row(
                                tight=True, spacing=8,
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(ft.Icons.PERSON_ADD_ALT_1, color=COR_BRANCO, size=18),
                                    ft.Text("Criar acesso do paciente", color=COR_BRANCO, size=13, weight=ft.FontWeight.BOLD),
                                ],
                            ),
                        )
                    ] if not paciente.get("usuario_id") else []),
                ),
            ),
            ft.ResponsiveRow(
                spacing=10,
                run_spacing=10,
                controls=[
                    ft.Container(
                        col={"xs": 12, "sm": 6},
                        content=ft.Container(
                            height=44, border_radius=10,
                            bgcolor=COR_VERDE_ESCURO, ink=True,
                            on_click=abrir_edicao,
                            alignment=ft.alignment.center,
                            content=ft.Row(
                                tight=True, spacing=8,
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(ft.Icons.EDIT_ROUNDED, color=COR_BRANCO, size=18),
                                    ft.Text(
                                        "Editar dados", color=COR_BRANCO,
                                        size=13, weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                            ),
                        ),
                    ),
                    ft.Container(
                        col={"xs": 12, "sm": 6},
                        content=ft.Container(
                            height=44, border_radius=10,
                            bgcolor=COR_ROSA_VIBRANTE, ink=True,
                            on_click=confirmar_arquivamento,
                            alignment=ft.alignment.center,
                            content=ft.Row(
                                tight=True, spacing=8,
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(ft.Icons.ARCHIVE_ROUNDED, color=COR_BRANCO, size=18),
                                    ft.Text(
                                        "Arquivar", color=COR_BRANCO,
                                        size=13, weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                            ),
                        ),
                    ),
                ],
            ),
        ]
        renderizar_linhas_lista()
        if abrir_modal_edicao:
            abrir_edicao()
        else:
            page.update()

    def renderizar_linhas_lista():
        lista_visual.controls.clear()
        largura = page.width or 1000
        eh_mobile = largura < 750
        cabecalho_tabela.visible = not eh_mobile

        if not pacientes_carregados:
            lista_visual.controls.append(
                ft.Container(
                    padding=30,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.PERSON_SEARCH, size=42, color=COR_VERDE_MEDIO),
                            ft.Text(
                                "Nenhum paciente encontrado.",
                                color=COR_TEXTO_SUAVE, size=13,
                            ),
                        ],
                    ),
                )
            )
            return

        for paciente in pacientes_carregados:
            paciente_id = paciente["id"]
            selecionado = paciente_id == paciente_selecionado["id"]
            iniciais = obter_iniciais(paciente.get("nome"))
            idade = formatar_idade(paciente.get("data_nascimento"))
            telefone = paciente.get("telefone") or "Não informado"
            email = paciente.get("email") or "E-mail não informado"

            botoes_acao = ft.Row(
                tight=True,
                spacing=6,
                controls=[
                    ft.Container(
                        width=32, height=32, border_radius=8,
                        bgcolor=COR_VERDE_ESCURO,
                        alignment=ft.alignment.center,
                        tooltip="Ver ficha", ink=True,
                        on_click=lambda e, pid=paciente_id: selecionar_paciente(pid),
                        content=ft.Icon(
                            ft.Icons.VISIBILITY_ROUNDED, color=COR_BRANCO, size=16
                        ),
                    ),
                    ft.Container(
                        width=32, height=32, border_radius=8,
                        bgcolor=COR_BRANCO,
                        border=ft.border.all(1, "#C8D1CC"),
                        alignment=ft.alignment.center,
                        tooltip="Editar paciente", ink=True,
                        on_click=lambda e, pid=paciente_id: selecionar_paciente(pid, True),
                        content=ft.Icon(
                            ft.Icons.EDIT_OUTLINED, color=COR_TEXTO, size=16
                        ),
                    ),
                ],
            )

            avatar_nome = ft.Row(
                spacing=10,
                expand=5 if not eh_mobile else True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=40, height=40, border_radius=20,
                        bgcolor=COR_VERDE_ESCURO,
                        alignment=ft.alignment.center,
                        content=ft.Text(
                            iniciais, size=13, weight=ft.FontWeight.BOLD,
                            color=COR_BRANCO,
                        ),
                    ),
                    ft.Column(
                        spacing=1, expand=True,
                        controls=[
                            ft.Text(
                                paciente.get("nome") or "Sem nome",
                                size=13, weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                f"{idade} • {telefone}" if eh_mobile else email,
                                size=11, color=COR_TEXTO_SUAVE,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                ],
            )

            if eh_mobile:
                conteudo_linha = ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[avatar_nome, botoes_acao],
                )
            else:
                conteudo_linha = ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        avatar_nome,
                        ft.Text(idade, size=12, color=COR_TEXTO, expand=2),
                        ft.Text(telefone, size=12, color=COR_TEXTO, expand=3),
                        ft.Container(
                            width=76, alignment=ft.alignment.center,
                            content=botoes_acao,
                        ),
                    ],
                )

            lista_visual.controls.append(
                ft.Container(
                    padding=ft.padding.symmetric(horizontal=12, vertical=10),
                    border_radius=10,
                    bgcolor="#E6F2EB" if selecionado else COR_BRANCO,
                    border=ft.border.only(bottom=ft.BorderSide(1, "#EFECE4")),
                    ink=True,
                    on_click=lambda e, pid=paciente_id: selecionar_paciente(pid),
                    content=conteudo_linha,
                )
            )

    def atualizar_lista(termo=""):
        nonlocal pacientes_carregados
        try:
            pacientes_carregados = obter_pacientes(termo)
            total = len(pacientes_carregados)
            texto_contador.value = (
                f"{total} paciente" if total == 1 else f"{total} pacientes"
            )
            renderizar_linhas_lista()
            page.update()
        except Exception as erro:
            avisar(f"Erro ao carregar pacientes: {erro}", "erro")

    def validar_dados(nome, nascimento, email):
        nome_valor = (nome.value or "").strip()
        if not nome_valor:
            avisar("Informe o nome do paciente.", "erro")
            return None

        data_valor = (nascimento.value or "").strip() or None
        if data_valor:
            try:
                data_obj = datetime.strptime(data_valor, "%Y-%m-%d").date()
                if data_obj > datetime.today().date():
                    raise ValueError
            except ValueError:
                avisar("Data inválida. Utilize AAAA-MM-DD.", "erro")
                return None

        email_valor = (email.value or "").strip().lower() or None
        if email_valor and ("@" not in email_valor or email_valor.startswith("@")):
            avisar("Informe um e-mail válido.", "erro")
            return None

        return nome_valor, data_valor, email_valor

    def abrir_cadastro(e=None):
        nome = criar_campo_texto("Nome completo *", icone=ft.Icons.PERSON)
        nascimento = criar_campo_texto(
            "Data de nascimento", dica="AAAA-MM-DD",
            icone=ft.Icons.CALENDAR_MONTH,
        )
        sexo = ft.Dropdown(
            label="Sexo",
            border_radius=10,
            border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
            options=[
                ft.dropdown.Option("Feminino"),
                ft.dropdown.Option("Masculino"),
                ft.dropdown.Option("Outro"),
                ft.dropdown.Option("Não informado"),
            ],
        )
        telefone = criar_campo_texto(
            "Telefone", dica="(91) 99999-9999", icone=ft.Icons.PHONE
        )
        email = criar_campo_texto("E-mail", icone=ft.Icons.EMAIL)
        observacoes = criar_campo_texto("Observações", multilinha=True)

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Cadastrar novo paciente",
                color=COR_VERDE_ESCURO, weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=460,
                content=ft.Column(
                    tight=True, spacing=12, scroll=ft.ScrollMode.AUTO,
                    controls=[nome, nascimento, sexo, telefone, email, observacoes],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.close(dialogo)),
                criar_botao_primario(
                    "Salvar paciente",
                    lambda e: salvar_cadastro(
                        dialogo, nome, nascimento, sexo, telefone, email, observacoes
                    ),
                    ft.Icons.SAVE,
                ),
            ],
        )
        page.open(dialogo)

    def salvar_cadastro(dialogo, nome, nascimento, sexo, telefone, email, observacoes):
        dados = validar_dados(nome, nascimento, email)
        if not dados:
            return
        nome_valor, data_valor, email_valor = dados

        try:
            with transacao() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO pacientes (
                        nome, data_nascimento, sexo, telefone, email, observacoes
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        nome_valor,
                        data_valor,
                        sexo.value or None,
                        (telefone.value or "").strip() or None,
                        email_valor,
                        (observacoes.value or "").strip() or None,
                    ),
                )
                novo_id = cursor.lastrowid
                conn.execute(
                    """
                    INSERT INTO pacientes_nutricionistas (
                        paciente_id, nutricionista_id, ativo
                    )
                    VALUES (?, ?, 1)
                    """,
                    (novo_id, nutricionista_id),
                )

            page.close(dialogo)
            atualizar_lista(campo_pesquisa.value or "")
            selecionar_paciente(novo_id)
            avisar("Paciente cadastrado com sucesso!")
        except Exception as erro:
            avisar(f"Não foi possível cadastrar: {erro}", "erro")

    def abrir_edicao(e=None):
        paciente_id = paciente_selecionado["id"]
        if not paciente_id:
            avisar("Selecione um paciente.", "erro")
            return

        paciente = obter_paciente(paciente_id)
        if not paciente:
            avisar("Paciente não encontrado.", "erro")
            return

        nome = criar_campo_texto(
            "Nome completo *", valor_inicial=paciente.get("nome") or ""
        )
        nascimento = criar_campo_texto(
            "Data de nascimento", dica="AAAA-MM-DD",
            valor_inicial=paciente.get("data_nascimento") or "",
        )
        opcoes_sexo = ["Feminino", "Masculino", "Outro", "Não informado"]
        sexo_atual = paciente.get("sexo")
        if sexo_atual and sexo_atual not in opcoes_sexo:
            opcoes_sexo.append(sexo_atual)

        sexo = ft.Dropdown(
            label="Sexo",
            value=sexo_atual,
            border_radius=10,
            border_color=COR_VERDE_ESCURO,
            focused_border_color=COR_ROSA_VIBRANTE,
            options=[ft.dropdown.Option(opcao) for opcao in opcoes_sexo],
        )
        telefone = criar_campo_texto(
            "Telefone", valor_inicial=paciente.get("telefone") or ""
        )
        email = criar_campo_texto(
            "E-mail", valor_inicial=paciente.get("email") or ""
        )
        observacoes = criar_campo_texto(
            "Observações", multilinha=True,
            valor_inicial=paciente.get("observacoes") or "",
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Editar paciente",
                color=COR_VERDE_ESCURO, weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=460,
                content=ft.Column(
                    tight=True, spacing=12, scroll=ft.ScrollMode.AUTO,
                    controls=[nome, nascimento, sexo, telefone, email, observacoes],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.close(dialogo)),
                criar_botao_primario(
                    "Salvar alterações",
                    lambda e: salvar_edicao(
                        dialogo, paciente_id, nome, nascimento,
                        sexo, telefone, email, observacoes,
                    ),
                    ft.Icons.SAVE,
                ),
            ],
        )
        page.open(dialogo)

    def salvar_edicao(
        dialogo, paciente_id, nome, nascimento, sexo, telefone, email, observacoes
    ):
        dados = validar_dados(nome, nascimento, email)
        if not dados:
            return
        nome_valor, data_valor, email_valor = dados

        try:
            with transacao() as conn:
                cursor = conn.execute(
                    """
                    UPDATE pacientes
                    SET nome = ?,
                        data_nascimento = ?,
                        sexo = ?,
                        telefone = ?,
                        email = ?,
                        observacoes = ?
                    WHERE id = ?
                      AND ativo = 1
                      AND EXISTS (
                          SELECT 1
                          FROM pacientes_nutricionistas AS pn
                          WHERE pn.paciente_id = pacientes.id
                            AND pn.nutricionista_id = ?
                            AND pn.ativo = 1
                      )
                    """,
                    (
                        nome_valor,
                        data_valor,
                        sexo.value or None,
                        (telefone.value or "").strip() or None,
                        email_valor,
                        (observacoes.value or "").strip() or None,
                        paciente_id,
                        nutricionista_id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise ValueError("Paciente não encontrado ou sem vínculo ativo.")

            page.close(dialogo)
            atualizar_lista(campo_pesquisa.value or "")
            selecionar_paciente(paciente_id)
            avisar("Dados do paciente atualizados com sucesso!")
        except Exception as erro:
            avisar(f"Erro ao atualizar: {erro}", "erro")

    def confirmar_arquivamento(e=None):
        paciente_id = paciente_selecionado["id"]
        if not paciente_id:
            avisar("Selecione um paciente.", "erro")
            return

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                "Arquivar paciente",
                color=COR_ROSA_VIBRANTE, weight=ft.FontWeight.BOLD,
            ),
            content=ft.Text(
                "Deseja arquivar este paciente? O histórico de avaliações e dietas será preservado.",
                size=14,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: page.close(dialogo)),
                criar_botao_destaque(
                    "Confirmar arquivamento",
                    lambda e: arquivar_paciente(dialogo, paciente_id),
                    ft.Icons.ARCHIVE_ROUNDED,
                ),
            ],
        )
        page.open(dialogo)

    def arquivar_paciente(dialogo, paciente_id):
        try:
            with transacao() as conn:
                cursor = conn.execute(
                    """
                    UPDATE pacientes_nutricionistas
                    SET ativo = 0
                    WHERE paciente_id = ?
                      AND nutricionista_id = ?
                      AND ativo = 1
                    """,
                    (paciente_id, nutricionista_id),
                )
                if cursor.rowcount == 0:
                    raise ValueError("Vínculo do paciente não encontrado ou já arquivado.")

            page.close(dialogo)
            paciente_selecionado["id"] = None
            corpo_ficha.controls = [
                ft.Container(
                    padding=30,
                    alignment=ft.alignment.center,
                    content=ft.Text(
                        "Paciente arquivado. Selecione outro paciente na lista.",
                        color=COR_TEXTO_SUAVE, size=13,
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            ]
            atualizar_lista(campo_pesquisa.value or "")
            avisar("Paciente arquivado com sucesso.", "info")
        except Exception as erro:
            avisar(f"Erro ao arquivar: {erro}", "erro")

    # Cabeçalho: título e botão Novo paciente.
    botao_novo_paciente = ft.Container(
        height=46,
        padding=ft.padding.symmetric(horizontal=20),
        border_radius=12,
        bgcolor=COR_ROSA_VIBRANTE,
        ink=True,
        on_click=abrir_cadastro,
        shadow=ft.BoxShadow(
            spread_radius=0, blur_radius=8,
            color="#22D81B60", offset=ft.Offset(0, 3),
        ),
        content=ft.Row(
            tight=True, spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.ADD_ROUNDED, color=COR_BRANCO, size=22),
                ft.Text(
                    "Novo paciente", color=COR_BRANCO,
                    size=14, weight=ft.FontWeight.BOLD,
                ),
            ],
        ),
    )

    cabecalho = ft.ResponsiveRow(
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=12, run_spacing=12,
        controls=[
            ft.Container(
                col={"xs": 12, "md": 8},
                content=ft.Row(
                    spacing=14,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.GROUPS_ROUNDED,
                            color=COR_VERDE_ESCURO, size=38,
                        ),
                        ft.Column(
                            spacing=2, expand=True,
                            controls=[
                                ft.Text(
                                    "Pacientes", size=26,
                                    weight=ft.FontWeight.BOLD,
                                    color=COR_VERDE_ESCURO,
                                ),
                                ft.Text(
                                    "Gerencie seus pacientes e acompanhe seus cadastros.",
                                    size=13, color=COR_TEXTO_SUAVE,
                                ),
                            ],
                        ),
                    ],
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 4},
                alignment=ft.alignment.center_right,
                content=botao_novo_paciente,
            ),
        ],
    )

    pill_contador = ft.Container(
        height=46,
        padding=ft.padding.symmetric(horizontal=16),
        border_radius=12,
        bgcolor="#E6EFE9",
        border=ft.border.all(1, "#CFE0D5"),
        content=ft.Row(
            tight=True, spacing=8,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.GROUPS_ROUNDED, color=COR_VERDE_ESCURO, size=20),
                texto_contador,
            ],
        ),
    )

    barra_busca = ft.ResponsiveRow(
        spacing=12, run_spacing=10,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(col={"xs": 12, "md": 9}, content=campo_pesquisa),
            ft.Container(col={"xs": 12, "md": 3}, content=pill_contador),
        ],
    )

    campo_pesquisa.on_change = lambda e: atualizar_lista(e.control.value or "")

    cartao_ficha = ft.Container(
        bgcolor=COR_BRANCO,
        border_radius=16,
        border=ft.border.all(1.5, "#E2DDD0"),
        padding=20,
        shadow=ft.BoxShadow(
            spread_radius=0, blur_radius=12,
            color="#10000000", offset=ft.Offset(0, 4),
        ),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.PERSON_ROUNDED,
                            color=COR_VERDE_ESCURO, size=24,
                        ),
                        ft.Text(
                            "Ficha do Paciente", size=18,
                            weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                        ),
                    ],
                ),
                ft.Divider(color="#EFECE4", height=1),
                corpo_ficha,
            ],
        ),
    )

    cartao_lista = ft.Container(
        bgcolor=COR_BRANCO,
        border_radius=16,
        border=ft.border.all(1.5, "#E2DDD0"),
        padding=18,
        shadow=ft.BoxShadow(
            spread_radius=0, blur_radius=12,
            color="#10000000", offset=ft.Offset(0, 4),
        ),
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.GROUPS_ROUNDED,
                            color=COR_VERDE_ESCURO, size=24,
                        ),
                        ft.Text(
                            "Lista de Pacientes", size=18,
                            weight=ft.FontWeight.BOLD, color=COR_TEXTO,
                        ),
                    ],
                ),
                cabecalho_tabela,
                lista_visual,
            ],
        ),
    )

    atualizar_lista()
    if pacientes_carregados:
        selecionar_paciente(pacientes_carregados[0]["id"])

    return ft.Column(
        spacing=16,
        controls=[
            cabecalho,
            barra_busca,
            ft.ResponsiveRow(
                spacing=16, run_spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    ft.Container(col={"xs": 12, "lg": 7}, content=cartao_lista),
                    ft.Container(col={"xs": 12, "lg": 5}, content=cartao_ficha),
                ],
            ),
        ],
    )


