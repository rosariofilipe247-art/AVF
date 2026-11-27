
import sqlite3
from database import conectar, transacao


class Dieta:
    ESTADOS_VALIDOS = ("RASCUNHO", "FINALIZADA", "ARQUIVADA")

    COLUNAS_DIETA = """
        id, paciente_id, nutricionista_id, nome,
        descricao, estado, versao_atual, criada_em, atualizada_em
    """

    COLUNAS_VERSAO = """
        id, dieta_id, numero_versao, titulo,
        orientacoes_gerais, observacoes, estado, criada_em, publicada_em
    """

    @staticmethod
    def _validar_id(valor, campo):
        if isinstance(valor, bool):
            raise ValueError(f"{campo} inválido.")

        try:
            identificador = int(valor)
        except (TypeError, ValueError):
            raise ValueError(f"{campo} inválido.")

        if identificador <= 0:
            raise ValueError(f"{campo} deve ser maior que zero.")

        return identificador

    # Mantém compatibilidade com chamadas antigas.
    validar_id = _validar_id

    @staticmethod
    def _validar_texto(valor, campo, obrigatorio=False):
        if valor is None and not obrigatorio:
            return None

        if not isinstance(valor, str):
            raise ValueError(f"O campo '{campo}' deve ser um texto válido.")

        valor = valor.strip()

        if obrigatorio and not valor:
            raise ValueError(f"O campo '{campo}' é obrigatório.")

        return valor or None

    # Mantém compatibilidade com chamadas antigas.
    validar_texto = _validar_texto

    @staticmethod
    def _validar_estado(estado):
        estado = Dieta._validar_texto(
            estado, "estado", obrigatorio=True
        ).upper()

        if estado not in Dieta.ESTADOS_VALIDOS:
            raise ValueError("Estado de dieta inválido.")

        return estado

    @staticmethod
    def _validar_numero_opcional(valor, campo):
        if valor is None or valor == "":
            return None

        if isinstance(valor, bool):
            raise ValueError(f"O campo '{campo}' deve ser numérico.")

        try:
            if isinstance(valor, str):
                valor = valor.strip().replace(",", ".")

            numero = float(valor)

        except (TypeError, ValueError) as erro:
            raise ValueError(
                f"Informe um valor numérico válido para '{campo}'."
            ) from erro

        if numero <= 0:
            raise ValueError(
                f"O campo '{campo}' deve ser maior que zero."
            )

        return numero

    @staticmethod
    def cadastrar(
        paciente_id,
        nutricionista_id,
        nome,
        descricao=None,
        titulo_versao="Versão 1",
        orientacoes_gerais=None,
        observacoes=None,
    ):
        """Cria uma nova dieta e sua primeira versão em rascunho."""

        paciente_id = Dieta._validar_id(paciente_id, "Paciente")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )
        nome = Dieta._validar_texto(
            nome, "nome da dieta", obrigatorio=True
        )
        descricao = Dieta._validar_texto(descricao, "descrição")
        titulo_versao = (
            Dieta._validar_texto(titulo_versao, "título da versão")
            or "Versão 1"
        )
        orientacoes_gerais = Dieta._validar_texto(
            orientacoes_gerais, "orientações gerais"
        )
        observacoes = Dieta._validar_texto(
            observacoes, "observações"
        )

        try:
            with transacao() as conn:
                paciente = conn.execute(
                    """
                    SELECT id
                    FROM pacientes
                    WHERE id = ? AND ativo = 1
                    """,
                    (paciente_id,),
                ).fetchone()

                if not paciente:
                    raise ValueError(
                        "Paciente não encontrado ou inativo."
                    )

                nutricionista = conn.execute(
                    """
                    SELECT id
                    FROM usuarios
                    WHERE id = ?
                    AND perfil = 'nutricionista'
                    AND ativo = 1
                    """,
                    (nutricionista_id,),
                ).fetchone()

                if not nutricionista:
                    raise ValueError(
                        "Nutricionista não encontrado ou inativo."
                    )

                cursor_dieta = conn.execute(
                    """
                    INSERT INTO dietas (
                        paciente_id,
                        nutricionista_id,
                        nome,
                        descricao,
                        estado,
                        versao_atual
                    )
                    VALUES (?, ?, ?, ?, 'RASCUNHO', 1)
                    """,
                    (
                        paciente_id,
                        nutricionista_id,
                        nome,
                        descricao,
                    ),
                )

                dieta_id = cursor_dieta.lastrowid

                cursor_versao = conn.execute(
                    """
                    INSERT INTO dietas_versoes (
                        dieta_id,
                        numero_versao,
                        titulo,
                        orientacoes_gerais,
                        observacoes,
                        estado
                    )
                    VALUES (?, 1, ?, ?, ?, 'RASCUNHO')
                    """,
                    (
                        dieta_id,
                        titulo_versao,
                        orientacoes_gerais,
                        observacoes,
                    ),
                )

                return {
                    "dieta_id": dieta_id,
                    "versao_id": cursor_versao.lastrowid,
                    "numero_versao": 1,
                }

        except sqlite3.IntegrityError as erro:
            raise ValueError(
                "Não foi possível cadastrar a dieta."
            ) from erro

    @staticmethod
    def criar_nova_versao(
        dieta_id,
        nutricionista_id,
        titulo=None,
        orientacoes_gerais=None,
        observacoes=None,
    ):
        """Cria uma nova versão em rascunho."""

        dieta_id = Dieta._validar_id(dieta_id, "Dieta")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )
        titulo = Dieta._validar_texto(titulo, "título")
        orientacoes_gerais = Dieta._validar_texto(
            orientacoes_gerais, "orientações gerais"
        )
        observacoes = Dieta._validar_texto(
            observacoes, "observações"
        )

        with transacao() as conn:
            dieta = conn.execute(
                """
                SELECT id, versao_atual
                FROM dietas
                WHERE id = ? AND nutricionista_id = ?
                """,
                (dieta_id, nutricionista_id),
            ).fetchone()

            if not dieta:
                raise ValueError("Dieta não encontrada.")

            proxima_versao = dieta["versao_atual"] + 1
            titulo_final = titulo or f"Versão {proxima_versao}"

            cursor = conn.execute(
                """
                INSERT INTO dietas_versoes (
                    dieta_id,
                    numero_versao,
                    titulo,
                    orientacoes_gerais,
                    observacoes,
                    estado
                )
                VALUES (?, ?, ?, ?, ?, 'RASCUNHO')
                """,
                (
                    dieta_id,
                    proxima_versao,
                    titulo_final,
                    orientacoes_gerais,
                    observacoes,
                ),
            )

            conn.execute(
                """
                UPDATE dietas
                SET versao_atual = ?,
                    atualizada_em = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (proxima_versao, dieta_id),
            )

            return {
                "dieta_id": dieta_id,
                "versao_id": cursor.lastrowid,
                "numero_versao": proxima_versao,
            }

    @staticmethod
    def _verificar_versao_rascunho(
        conn, versao_id, nutricionista_id
    ):
        versao = conn.execute(
            """
            SELECT v.id
            FROM dietas_versoes v
            JOIN dietas d ON d.id = v.dieta_id
            WHERE v.id = ?
            AND d.nutricionista_id = ?
            AND v.estado = 'RASCUNHO'
            """,
            (versao_id, nutricionista_id),
        ).fetchone()

        if not versao:
            raise ValueError(
                "Versão da dieta não encontrada ou já finalizada."
            )

    @staticmethod
    def adicionar_refeicao(
        versao_id,
        nutricionista_id,
        nome,
        horario=None,
        descricao=None,
        ordem=0,
    ):
        """Adiciona uma refeição a uma versão em rascunho."""

        versao_id = Dieta._validar_id(versao_id, "Versão")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )
        nome = Dieta._validar_texto(
            nome, "nome da refeição", obrigatorio=True
        )
        horario = Dieta._validar_texto(horario, "horário")
        descricao = Dieta._validar_texto(descricao, "descrição")

        with transacao() as conn:
            Dieta._verificar_versao_rascunho(
                conn, versao_id, nutricionista_id
            )

            cursor = conn.execute(
                """
                INSERT INTO refeicoes (
                    versao_id, nome, horario, descricao, ordem
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    versao_id,
                    nome,
                    horario,
                    descricao,
                    int(ordem),
                ),
            )

            return cursor.lastrowid

    @staticmethod
    def adicionar_alimento(
        refeicao_id,
        nutricionista_id,
        nome,
        quantidade=None,
        unidade=None,
        medida_caseira=None,
        observacoes=None,
        ordem=0,
    ):
        """Adiciona um alimento a uma refeição em rascunho."""

        refeicao_id = Dieta._validar_id(refeicao_id, "Refeição")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )
        nome = Dieta._validar_texto(
            nome, "nome do alimento", obrigatorio=True
        )
        quantidade = Dieta._validar_numero_opcional(
            quantidade, "quantidade"
        )
        unidade = Dieta._validar_texto(unidade, "unidade")
        medida_caseira = Dieta._validar_texto(
            medida_caseira, "medida caseira"
        )
        observacoes = Dieta._validar_texto(
            observacoes, "observações"
        )

        with transacao() as conn:
            refeicao = conn.execute(
                """
                SELECT r.id
                FROM refeicoes r
                JOIN dietas_versoes v ON v.id = r.versao_id
                JOIN dietas d ON d.id = v.dieta_id
                WHERE r.id = ?
                AND d.nutricionista_id = ?
                AND v.estado = 'RASCUNHO'
                """,
                (refeicao_id, nutricionista_id),
            ).fetchone()

            if not refeicao:
                raise ValueError(
                    "Refeição não encontrada ou versão já finalizada."
                )

            cursor = conn.execute(
                """
                INSERT INTO alimentos_refeicao (
                    refeicao_id,
                    nome,
                    quantidade,
                    unidade,
                    medida_caseira,
                    observacoes,
                    ordem
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    refeicao_id,
                    nome,
                    quantidade,
                    unidade,
                    medida_caseira,
                    observacoes,
                    int(ordem),
                ),
            )

            return cursor.lastrowid

    @staticmethod
    def adicionar_orientacao(
        versao_id,
        nutricionista_id,
        conteudo,
        titulo=None,
        ordem=0,
    ):
        """Adiciona uma orientação extra à versão da dieta."""

        versao_id = Dieta._validar_id(versao_id, "Versão")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )
        titulo = Dieta._validar_texto(titulo, "título")
        conteudo = Dieta._validar_texto(
            conteudo, "conteúdo", obrigatorio=True
        )

        with transacao() as conn:
            Dieta._verificar_versao_rascunho(
                conn, versao_id, nutricionista_id
            )

            cursor = conn.execute(
                """
                INSERT INTO orientacoes_dieta (
                    versao_id, titulo, conteudo, ordem
                )
                VALUES (?, ?, ?, ?)
                """,
                (versao_id, titulo, conteudo, int(ordem)),
            )

            return cursor.lastrowid

    @staticmethod
    def finalizar_versao(versao_id, nutricionista_id):
        """Finaliza e publica uma versão para o paciente."""

        versao_id = Dieta._validar_id(versao_id, "Versão")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )

        with transacao() as conn:
            row = conn.execute(
                """
                SELECT v.dieta_id
                FROM dietas_versoes v
                JOIN dietas d ON d.id = v.dieta_id
                WHERE v.id = ?
                AND d.nutricionista_id = ?
                AND v.estado = 'RASCUNHO'
                """,
                (versao_id, nutricionista_id),
            ).fetchone()

            if not row:
                raise ValueError(
                    "Versão não encontrada ou não está em rascunho."
                )

            conn.execute(
                """
                UPDATE dietas_versoes
                SET estado = 'FINALIZADA',
                    publicada_em = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (versao_id,),
            )

            conn.execute(
                """
                UPDATE dietas
                SET estado = 'FINALIZADA',
                    atualizada_em = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (row["dieta_id"],),
            )

    @staticmethod
    def buscar_versao_completa(versao_id):
        """Busca versão, refeições, alimentos e orientações."""

        versao_id = Dieta._validar_id(versao_id, "Versão")
        conn = conectar()

        try:
            versao = conn.execute(
                f"""
                SELECT {Dieta.COLUNAS_VERSAO}
                FROM dietas_versoes
                WHERE id = ?
                """,
                (versao_id,),
            ).fetchone()

            if not versao:
                return None

            dados = dict(versao)

            refeicoes = conn.execute(
                """
                SELECT id, nome, horario, descricao, ordem
                FROM refeicoes
                WHERE versao_id = ?
                ORDER BY ordem ASC, id ASC
                """,
                (versao_id,),
            ).fetchall()

            lista_refeicoes = []

            for ref in refeicoes:
                ref_dict = dict(ref)

                alimentos = conn.execute(
                    """
                    SELECT
                        id, nome, quantidade, unidade,
                        medida_caseira, observacoes, ordem
                    FROM alimentos_refeicao
                    WHERE refeicao_id = ?
                    ORDER BY ordem ASC, id ASC
                    """,
                    (ref["id"],),
                ).fetchall()

                ref_dict["alimentos"] = [
                    dict(alimento) for alimento in alimentos
                ]

                lista_refeicoes.append(ref_dict)

            orientacoes = conn.execute(
                """
                SELECT id, titulo, conteudo, ordem
                FROM orientacoes_dieta
                WHERE versao_id = ?
                ORDER BY ordem ASC, id ASC
                """,
                (versao_id,),
            ).fetchall()

            dados["refeicoes"] = lista_refeicoes
            dados["orientacoes"] = [
                dict(orientacao) for orientacao in orientacoes
            ]

            return dados

        finally:
            conn.close()

    @staticmethod
    def listar_por_paciente(paciente_id, nutricionista_id):
        """Lista as dietas de um paciente para a nutricionista."""

        paciente_id = Dieta._validar_id(paciente_id, "Paciente")
        nutricionista_id = Dieta._validar_id(
            nutricionista_id, "Nutricionista"
        )

        conn = conectar()

        try:
            dietas = conn.execute(
                f"""
                SELECT {Dieta.COLUNAS_DIETA}
                FROM dietas
                WHERE paciente_id = ?
                AND nutricionista_id = ?
                ORDER BY criada_em DESC, id DESC
                """,
                (paciente_id, nutricionista_id),
            ).fetchall()

            return [dict(dieta) for dieta in dietas]

        finally:
            conn.close()

    @staticmethod
    def listar_para_paciente(usuario_id):
        """Lista as versões finalizadas do paciente autenticado."""

        usuario_id = Dieta._validar_id(usuario_id, "Usuário")
        conn = conectar()

        try:
            paciente = conn.execute(
                """
                SELECT id
                FROM pacientes
                WHERE usuario_id = ? AND ativo = 1
                """,
                (usuario_id,),
            ).fetchone()

            if not paciente:
                return []

            versoes = conn.execute(
                """
                SELECT
                    d.id AS dieta_id,
                    d.nome AS nome_dieta,
                    d.descricao AS descricao_dieta,
                    v.id AS versao_id,
                    v.numero_versao,
                    v.titulo,
                    v.orientacoes_gerais,
                    v.publicada_em
                FROM dietas_versoes v
                JOIN dietas d ON d.id = v.dieta_id
                WHERE d.paciente_id = ?
                AND v.estado = 'FINALIZADA'
                ORDER BY v.publicada_em DESC, v.id DESC
                """,
                (paciente["id"],),
            ).fetchall()

            return [dict(versao) for versao in versoes]

        finally:
            conn.close()
