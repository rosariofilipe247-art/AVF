import sqlite3

from database import conectar
from services.seguranca import Seguranca


class Usuario:
  

    PERFIS_VALIDADOS = ("nutricionista", "paciente")
    COLUNAS_SEGURAS = "id, nome, email, perfil, ativo, criado_em"
    PREFIXOS_HASH_VALIDO = ("pbkdf2:", "scrypt:")

    @staticmethod
    def _validar_texto(valor, nome_campo):
        if not isinstance(valor, str):
            raise ValueError(f"{nome_campo} precisa ser um texto.")

        valor = valor.strip()

        if not valor:
            raise ValueError(f"{nome_campo} não pode ficar vazio.")

        return valor

    @staticmethod
    def _validar_hash(senha_hash):
        if not isinstance(senha_hash, str) or not senha_hash.strip():
            raise ValueError("Hash de senha inválido.")

        if not senha_hash.startswith(Usuario.PREFIXOS_HASH_VALIDO):
            raise ValueError("O hash da senha não utiliza um formato aceito.")

        return senha_hash

    @staticmethod
    def cadastrar(nome, email, senha_hash, perfil):
        nome = Usuario._validar_texto(nome, "Nome")
        email = Seguranca.normalizar_email(email)
        senha_hash = Usuario._validar_hash(senha_hash)

        if perfil not in Usuario.PERFIS_VALIDADOS:
            raise ValueError("Perfil de usuário inválido.")

        conexao = conectar()

        try:
            cursor = conexao.execute(
                """
                INSERT INTO usuarios (nome, email, senha_hash, perfil)
                VALUES (?, ?, ?, ?)
                """,
                (nome, email, senha_hash, perfil)
            )
            conexao.commit()
            return cursor.lastrowid

        except sqlite3.IntegrityError as erro:
            conexao.rollback()
            raise ValueError("Este e-mail já está cadastrado.") from erro

        finally:
            conexao.close()

    @staticmethod
    def buscar_por_email(email, incluir_senha=False):
        email = Seguranca.normalizar_email(email)

        colunas = (
            "id, nome, email, senha_hash, perfil, ativo, criado_em"
            if incluir_senha
            else Usuario.COLUNAS_SEGURAS
        )

        conexao = conectar()

        try:
            registro = conexao.execute(
                f"SELECT {colunas} FROM usuarios WHERE email = ? LIMIT 1",
                (email,)
            ).fetchone()

            return dict(registro) if registro is not None else None

        finally:
            conexao.close()

    @staticmethod
    def buscar_por_id(usuario_id):
        conexao = conectar()

        try:
            registro = conexao.execute(
                f"SELECT {Usuario.COLUNAS_SEGURAS} "
                "FROM usuarios WHERE id = ? LIMIT 1",
                (usuario_id,)
            ).fetchone()

            return dict(registro) if registro is not None else None

        finally:
            conexao.close()

    @staticmethod
    def listar(perfil=None, incluir_inativos=False):
        if perfil is not None and perfil not in Usuario.PERFIS_VALIDADOS:
            raise ValueError("Perfil de usuário inválido.")

        sql = f"SELECT {Usuario.COLUNAS_SEGURAS} FROM usuarios"
        condicoes = []
        parametros = []

        if perfil is not None:
            condicoes.append("perfil = ?")
            parametros.append(perfil)

        if not incluir_inativos:
            condicoes.append("ativo = ?")
            parametros.append(1)

        if condicoes:
            sql += " WHERE " + " AND ".join(condicoes)

        sql += " ORDER BY nome"

        conexao = conectar()

        try:
            registros = conexao.execute(sql, parametros).fetchall()
            return [dict(registro) for registro in registros]

        finally:
            conexao.close()

    @staticmethod
    def atualizar(usuario_id, nome=None, email=None):
        campos = []
        valores = []

        if nome is not None:
            nome = Usuario._validar_texto(nome, "Nome")
            campos.append("nome = ?")
            valores.append(nome)

        if email is not None:
            email = Seguranca.normalizar_email(email)
            campos.append("email = ?")
            valores.append(email)

        if not campos:
            raise ValueError("Informe ao menos um dado para atualizar.")

        valores.append(usuario_id)
        sql = f"UPDATE usuarios SET {', '.join(campos)} WHERE id = ?"

        conexao = conectar()

        try:
            cursor = conexao.execute(sql, valores)

            if cursor.rowcount == 0:
                conexao.rollback()
                raise ValueError("Usuário não encontrado.")

            conexao.commit()
            return True

        except sqlite3.IntegrityError as erro:
            conexao.rollback()
            raise ValueError("Este e-mail já está cadastrado.") from erro

        finally:
            conexao.close()

    @staticmethod
    def alterar_senha(usuario_id, senha_hash):
        senha_hash = Usuario._validar_hash(senha_hash)
        conexao = conectar()

        try:
            cursor = conexao.execute(
                "UPDATE usuarios SET senha_hash = ? WHERE id = ?",
                (senha_hash, usuario_id)
            )

            if cursor.rowcount == 0:
                conexao.rollback()
                raise ValueError("Usuário não encontrado.")

            conexao.commit()
            return True

        finally:
            conexao.close()

    @staticmethod
    def alterar_estado(usuario_id, ativo):
        if not isinstance(ativo, bool):
            raise ValueError("O estado deve ser True ou False.")

        conexao = conectar()

        try:
            cursor = conexao.execute(
                "UPDATE usuarios SET ativo = ? WHERE id = ?",
                (int(ativo), usuario_id)
            )

            if cursor.rowcount == 0:
                conexao.rollback()
                raise ValueError("Usuário não encontrado.")

            conexao.commit()
            return True

        finally:
            conexao.close()
