from datetime import datetime, timedelta, timezone

from config import Config
from database import conectar, transacao
from models.usuario import Usuario
from services.seguranca import Seguranca


class Auth:
   

    PERFIS_VALIDOS = ("nutricionista", "paciente")

    DURACAO_SESSAO_MINUTOS = getattr(
        Config, "SESSION_EXPIRE_MINUTES", 120
    )

    @staticmethod
    def validar_id(usuario_id):
        if isinstance(usuario_id, bool):
            raise ValueError("ID do usuário inválido.")

        try:
            numero = int(usuario_id)
        except (TypeError, ValueError):
            raise ValueError("ID do usuário inválido.")

        if numero <= 0 or str(numero) != str(usuario_id).strip():
            raise ValueError("ID do usuário inválido.")

        return numero

    @staticmethod
    def data_atual():
        return datetime.now(timezone.utc).replace(tzinfo=None)

    @staticmethod
    def usuario_seguro(usuario):
        if usuario is None:
            return None

        dados = dict(usuario)

        usuario_id = (
            dados.get("id")
            if "id" in dados
            else dados.get("usuario_id")
        )

        return {
            "id": usuario_id,
            "nome": dados["nome"],
            "email": dados["email"],
            "perfil": dados["perfil"],
            "ativo": dados["ativo"],
            "criado_em": dados.get("criado_em"),
        }

    @classmethod
    def validar_perfil(cls, perfil):
        if perfil not in cls.PERFIS_VALIDOS:
            raise ValueError("Perfil de usuário inválido.")

        return perfil

    @staticmethod
    def registrar_auditoria(
        conn, usuario_id, acao, detalhes=None
    ):
        conn.execute(
            """
            INSERT INTO auditoria(
                usuario_id,
                acao,
                entidade,
                detalhes
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                usuario_id,
                acao,
                "AUTENTICACAO",
                detalhes,
            ),
        )

    @staticmethod
    def hash_precisa_migra(senha_hash):
        if not isinstance(senha_hash, str):
            return False

        if not senha_hash.strip():
            return False

        if hasattr(Seguranca, "precisa_atualizar_hash"):
            return Seguranca.precisa_atualizar_hash(
                senha_hash
            )

        return senha_hash.startswith("scrypt:")

    @classmethod
    def login(cls, email, senha):

        email = Seguranca.normalizar_email(email)

        if not isinstance(senha, str) or not senha:
            raise ValueError("Informe uma senha válida.")

        if len(senha) > Seguranca.TAMANHO_MAXIMO_SENHA:
            raise ValueError("Senha inválida.")

        registro_usuario = Usuario.buscar_por_email(
            email,
            incluir_senha=True,
        )

        if not registro_usuario:
            raise PermissionError(
                "E-mail ou senha incorreto."
            )

        # Não sobrescreve a classe Usuario importada
        usuario = dict(registro_usuario)

        if usuario.get("ativo") != 1:
            raise PermissionError(
                "Esta conta está desativada."
            )

        cls.validar_perfil(usuario["perfil"])

        senha_hash = usuario.get("senha_hash")

        if not Seguranca.verificar_senha(
            senha_hash,
            senha,
        ):
            raise PermissionError(
                "E-mail ou senha incorreto."
            )

        novo_hash = None

        if cls.hash_precisa_migra(senha_hash):
            novo_hash = Seguranca.gerar_hash_senha(
                senha
            )

        token, token_hash = Seguranca.gerar_token_seguro()

        agora = cls.data_atual()

        expiracao = agora + timedelta(
            minutes=cls.DURACAO_SESSAO_MINUTOS
        )

        expiracao_texto = expiracao.isoformat(
            timespec="seconds"
        )

        with transacao() as conn:

            if novo_hash:
                conn.execute(
                    """
                    UPDATE usuarios
                    SET senha_hash = ?
                    WHERE id = ?
                    """,
                    (
                        novo_hash,
                        usuario["id"],
                    ),
                )

            conn.execute(
                """
                INSERT INTO sessoes (
                    usuario_id,
                    token_hash,
                    expira_em
                )
                VALUES (?, ?, ?)
                """,
                (
                    usuario["id"],
                    token_hash,
                    expiracao_texto,
                ),
            )

            cls.registrar_auditoria(
                conn,
                usuario["id"],
                "LOGIN",
                "Login realizado com sucesso.",
            )

        return {
            "usuario": cls.usuario_seguro(usuario),
            "token": token,
            "expira_em": expiracao_texto,
        }

    @classmethod
    def obter_usuario_atual(cls, token):

        if not isinstance(token, str) or not token.strip():
            return None

        token_hash = Seguranca.hash_token(token)

        conn = conectar()

        try:
            sessao = conn.execute(
                """
                SELECT
                    s.id AS sessao_id,
                    s.usuario_id,
                    s.expira_em,
                    s.revogada,
                    u.id,
                    u.nome,
                    u.email,
                    u.perfil,
                    u.ativo,
                    u.criado_em

                FROM sessoes s

                INNER JOIN usuarios u
                    ON u.id = s.usuario_id

                WHERE s.token_hash = ?

                LIMIT 1
                """,
                (token_hash,),
            ).fetchone()

            if not sessao:
                return None

            if sessao["revogada"] != 0:
                return None

            if sessao["ativo"] != 1:
                return None

            if sessao["perfil"] not in cls.PERFIS_VALIDOS:
                return None

            try:
                expiracao = datetime.fromisoformat(
                    sessao["expira_em"]
                )

            except (TypeError, ValueError):
                return None

            if expiracao <= cls.data_atual():

                conn.execute(
                    """
                    UPDATE sessoes
                    SET revogada = 1
                    WHERE id = ?
                    """,
                    (sessao["sessao_id"],),
                )

                conn.commit()

                return None

            return cls.usuario_seguro(sessao)

        finally:
            conn.close()

    @classmethod
    def esta_autenticado(cls, token):
        return cls.obter_usuario_atual(token) is not None

    @classmethod
    def exigir_login(cls, token):

        usuario = cls.obter_usuario_atual(token)

        if not usuario:
            raise PermissionError(
                "Sua sessão expirou. Faça login novamente."
            )

        return usuario

    @classmethod
    def exigir_perfil(cls, token, *perfis):

        if not perfis:
            raise ValueError(
                "Informe pelo menos um perfil autorizado."
            )

        if not set(perfis).issubset(cls.PERFIS_VALIDOS):
            raise ValueError("Perfil de acesso inválido.")

        usuario = cls.exigir_login(token)

        if usuario["perfil"] not in perfis:
            raise PermissionError(
                "Você não tem permissão para acessar este recurso."
            )

        return usuario

    @classmethod
    def logout(cls, token):

        if not isinstance(token, str) or not token.strip():
            return False

        token_hash = Seguranca.hash_token(token)

        with transacao() as conn:

            sessao = conn.execute(
                """
                SELECT
                    id,
                    usuario_id,
                    revogada
                FROM sessoes
                WHERE token_hash = ?
                LIMIT 1
                """,
                (token_hash,),
            ).fetchone()

            if not sessao or sessao["revogada"] == 1:
                return False

            conn.execute(
                """
                UPDATE sessoes
                SET revogada = 1
                WHERE id = ?
                """,
                (sessao["id"],),
            )

            cls.registrar_auditoria(
                conn,
                sessao["usuario_id"],
                "LOGOUT",
                "Sessão encerrada.",
            )

            return True

    @classmethod
    def revogar_todas_sessoes(cls, usuario_id):

        usuario_id = cls.validar_id(usuario_id)

        with transacao() as conn:

            resultado = conn.execute(
                """
                UPDATE sessoes
                SET revogada = 1
                WHERE usuario_id = ?
                AND revogada = 0
                """,
                (usuario_id,),
            )

            cls.registrar_auditoria(
                conn,
                usuario_id,
                "REVOGACAO_SESSOES",
                "Todas as sessões foram encerradas.",
            )

            return resultado.rowcount

