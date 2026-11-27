from datetime import date, datetime
import sqlite3

from database import conectar, transacao

class Paciente:

    COLUNAS_SEGURAS = (
        """
        id, usuario_id, nome, data_nascimento,
        sexo, telefone, email, observacoes, ativo, criado_em
        """
    )

    @staticmethod
    def _validar_texto(valor, campo, obrigatorio=False):
        """Valida campos texto."""

        if valor is None and not obrigatorio:
            return None

        if not isinstance(valor, str):
            raise ValueError(f"O campo '{campo}' deve ser um texto válido.")

        valor = valor.strip()

        if obrigatorio and not valor:
            raise ValueError(f"O campo '{campo}' é obrigatorio.")

        return valor or None

    @staticmethod
    def _validar_data_nascimento(data_str):
        """Valida o formato AAA-MM-DD e garante que não seja uma data futura."""
        data_limpa = Paciente._validar_texto(data_str, "data de nascimento")

        if not data_limpa:
            return None

        try:
            data_obj = datetime.strptime(data_limpa, "%Y-%m-%d").date()
        except ValueError as erro:
            raise ValueError(
                "Data de nascimento inválida. Utilize o formato AAA-MM-DD."
            ) from erro

        if data_obj > date.today():
            raise ValueError("A data de nascimento não pode der futura.")

        return data_limpa

    @staticmethod
    def calcular_idade(data_nascimento):
        """Calcula a idade em anos a partir de uma data 'AAAA-MM-DD'."""
        if not data_nascimento:
            return None

        try:
            nasc = datetime.strptime(data_nascimento, "%Y-%m-%d").date()
            hoje = date.today()
            return (
                hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
            )
        except ValueError:
            return None

    @staticmethod
    def cadastrar(
        nome,
        data_nascimento=None,
        sexo=None,
        telefone=None,
        email=None,
        observacoes=None,
        usuario_id=None
    ):
        """Cadastra um novo paciente."""

        nome = Paciente._validar_texto(nome, "nome", obrigatorio=True)

        data_nascimento = Paciente._validar_data_nascimento(data_nascimento)

        sexo = Paciente._validar_texto(sexo, "sexo")
        telefone = Paciente._validar_texto(telefone, "telefone")
        email = Paciente._validar_texto(email, "e-mail")

        if email:
            email = email.lower()

            if "@" not in email:
                raise ValueError("Informe um e-mail válido.")

        observacoes = Paciente._validar_texto(observacoes, "observações")

        if usuario_id is not None:
            if (
                isinstance(usuario_id, bool) or not isinstance(usuario_id, int) or usuario_id <= 0
            ):
                raise ValueError("Usuário vinculado inválido.")

        try:
            with transacao() as conn:
                cursor = conn.execute(
                    """
                            INSERT INTO pacientes(
                                usuario_id,
                                nome,
                                data_nascimento,
                                sexo,
                                telefone,
                                email,
                                observacoes
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    (
                        usuario_id,
                        nome,
                        data_nascimento,
                        sexo,
                        telefone,
                        email,
                        observacoes
                    ),
                )

                return cursor.lastrowid

        except sqlite3.IntegrityError as erro:
            raise ValueError(
                "Não foi possível cadastrar o paciente."
                "Verifique o usuário vinculado."
            ) from erro

    @staticmethod
    def buscar_por_id(paciente_id, incluir_arquivados=False):
        """Busca um paciente pelo identificador."""

        conn = conectar()

        try:
            sql = f"""
                        SELECT {Paciente.COLUNAS_SEGURAS}
                        FROM pacientes
                        WHERE id = ?
                    """

            parametros = [paciente_id]

            if not incluir_arquivados:
                sql += "AND ativo = 1"

            paciente = conn.execute(sql, parametros).fetchone()

            return dict(paciente) if paciente else None

        finally:
            conn.close()

    @staticmethod
    def buscar_por_usuario_id(usuario_id, incluir_arquivados=False):
        """Busca a ficha do paciente associada a uma conta de usuário."""

        conn = conectar()

        try:
            sql = f"""
                        SELECT {Paciente.COLUNAS_SEGURAS}
                        FROM pacientes
                        WHERE usuario_id = ?
                    """

            parametros = [usuario_id]

            if not incluir_arquivados:
                sql += "AND atvo = 1"

            paciente = conn.execute(sql, parametros).fetchone()

            return dict(paciente) if paciente else None

        finally:
            conn.close()

    @staticmethod
    def listar(incluir_arquivados=False):
        """Lista os pacientes cadastrados."""

        conn = conectar()

        try:
            sql = f"""
                        SELECT {Paciente.COLUNAS_SEGURAS}
                        FROM pacientes
                    """

            if not incluir_arquivados:
                sql += "WHERE ativo = 1"

            sql += "ORDER BY nome"

            Pacientes = conn.execute(sql).fetchall()

            return [dict(paciente) for paciente in Pacientes]

        finally:
            conn.close()

    @staticmethod
    def pesquisar(termo, incluir_arquivados=False):
        """Pesquisa pacientes por nome, e-mail ou telefone."""

        termo = Paciente._validar_texto(termo, "pesquisa", obrigatorio=True)

        conn = conectar()

        try:
            sql = f"""
                        SELECT {Paciente.COLUNAS_SEGURAS}
                        FROM pacientes
                        WHERE (
                            nome LIKE ?
                            OR email LIKE ?
                            OR telefone LIKE ?
                        )
                    """

            busca = f"%{termo}%"
            parametros = [busca, busca, busca]

            if not incluir_arquivados:
                sql += "AND ativo = 1"

            sql += "ORDER BY nome"

            pacientes = conn.execute(sql, parametros).fetchall()

            return [dict(paciente) for paciente in pacientes]

        finally:
            conn.close()

    @staticmethod
    def atualizar(
        paciente_id,
        nome=None,
        data_nascimento=None,
        sexo=None,
        telefone=None,
        email=None,
        observacoes=None
    ):
        """Atualiza os dados de um  paciente."""

        dados = {
            "nome": nome,
            "data_nascimento": data_nascimento,
            "sexo": sexo,
            "telefone": telefone,
            "email": email,
            'observacoes': observacoes,
        }

        campos = []
        parametros = []

        for campo, valor in dados.items():

            if valor is None:
                continue

            if campo == "data_nascimento":
                valor = Paciente._validar_data_nascimento(valor)
            else:
                valor = Paciente._validar_texto(valor, campo, obrigatorio=(campo == "nome")
                )

            if campo == "email" and valor:
                valor = valor.lower()

                if "@" not in valor:
                    raise ValueError("Informe um e-mail válido.")

            campo.append(f"{campo} = ?")
            parametros.append(valor)

            if not campos:
                raise ValueError("Nenhum dado foi informado.")

            parametros.append(paciente_id)

            with transacao() as conn:
                cursor = conn.execute(
                    f"""
                            UPDATE pacientes
                            SET {", ".join(campos)}
                            WHERE id = ?
                            AND ativo = 1
                            """,
                    parametros,
                )

                if cursor.rowcount == 0:
                    raise ValueError("Paciente não encontrado ou arquivado.")

        @staticmethod
        def arquivar(paciente_id):
            """Arquiva um paciente sem apagar seu histórico."""

            with transacao() as conn:
                cursor = conn.cursor(
                    """
                        UPDATE pacientes
                        SET ativo = 0
                        WHERE id = ?
                        AND ativo = 1
                        """,
                    (paciente_id,),
                )

                if cursor.rowcount == 0:
                    raise ValueError("Paciente não encontrado ou já arquivado.")

    @staticmethod
    def reativar(paciente_id):
        """Reativa um paciente arquivado."""

        with transacao() as conn:
            cursor = conn.execute(
                """
                    UPDARE pacientes
                    SET ativo = 1
                    WHERE id = ?
                    AND ativo = 0
                    """,
                (paciente_id,),
            )

            if cursor.rowcount == 0:
                raise ValueError("Paciente não encontrado ou já está ativo.")