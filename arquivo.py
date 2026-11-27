
from pathlib import PurePosixPath, PureWindowsPath
import sqlite3

from config import config
from database import conectar, transacao


class Arquivo:

    COLUNAS = """
        id, paciente_id, avaliacao_id, nome_original,
        caminho_arquivo, tamanho_bytes, criado_em
    """

    TAMANHO_MAXIMO = config.MAX_UPLOAD_SIZE

    @staticmethod
    def _validar_id(valor, campo):
        if isinstance(valor, bool):
            raise ValueError(f"Informe um {campo} válido.")

        try:
            identificador = int(valor)
        except (TypeError, ValueError):
            raise ValueError(f"Informe um {campo} válido.")

        if identificador <= 0:
            raise ValueError(f"Informe um {campo} válido.")

        return identificador

    @staticmethod
    def _validar_texto(valor, campo):
        if not isinstance(valor, str):
            raise ValueError(f"O campo '{campo}' é obrigatório.")

        valor = valor.strip()

        if not valor:
            raise ValueError(f"O campo '{campo}' é obrigatório.")

        return valor

    @staticmethod
    def _validar_nome_original(nome_original):
        nome = Arquivo._validar_texto(
            nome_original, "nome do arquivo"
        )

        if (
            "/" in nome
            or "\\" in nome
            or nome in (".", "..")
        ):
            raise ValueError(
                "Informe somente o nome do arquivo."
            )

        return nome

    # Compatibilidade com chamadas anteriores.
    validar_nome_original = _validar_nome_original

    @staticmethod
    def _validar_caminho(caminho_arquivo):
        caminho = Arquivo._validar_texto(
            caminho_arquivo, "caminho do arquivo"
        )

        caminho_posix = PurePosixPath(caminho)
        caminho_windows = PureWindowsPath(caminho)

        if (
            caminho_posix.is_absolute()
            or caminho_windows.is_absolute()
            or caminho_windows.drive
            or ".." in caminho_posix.parts
            or ".." in caminho_windows.parts
        ):
            raise ValueError(
                "O caminho de armazenamento é inválido."
            )

        return caminho

    @staticmethod
    def _validar_tamanho(tamanho_bytes):
        if (
            isinstance(tamanho_bytes, bool)
            or not isinstance(tamanho_bytes, int)
            or tamanho_bytes <= 0
        ):
            raise ValueError(
                "O tamanho do arquivo deve ser válido."
            )

        if tamanho_bytes > Arquivo.TAMANHO_MAXIMO:
            limite_mb = Arquivo.TAMANHO_MAXIMO / (1024 * 1024)

            raise ValueError(
                f"O arquivo ultrapassa o limite de "
                f"{limite_mb:.0f} MB."
            )

        return tamanho_bytes

    # Compatibilidade com o nome antigo.
    _validr_tamanho = _validar_tamanho

    @staticmethod
    def validar_paciente(conn, paciente_id):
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

    # Compatibilidade com chamadas internas.
    _validar_paciente = validar_paciente

    @staticmethod
    def validar_avaliacao(conn, avaliacao_id, paciente_id):
        if avaliacao_id is None:
            return

        avaliacao_id = Arquivo._validar_id(
            avaliacao_id, "ID da avaliação"
        )

        avaliacao = conn.execute(
            """
            SELECT id
            FROM avaliacoes
            WHERE id = ? AND paciente_id = ?
            """,
            (avaliacao_id, paciente_id),
        ).fetchone()

        if not avaliacao:
            raise ValueError(
                "A avaliação informada não pertence ao paciente."
            )

    @staticmethod
    def cadastrar(
        paciente_id,
        nome_original,
        caminho_arquivo,
        tamanho_bytes,
        avaliacao_id=None,
    ):
        """Registra um arquivo pertencente a um paciente."""

        paciente_id = Arquivo._validar_id(
            paciente_id, "ID do paciente"
        )

        nome_original = Arquivo._validar_nome_original(
            nome_original
        )

        caminho_arquivo = Arquivo._validar_caminho(
            caminho_arquivo
        )

        tamanho_bytes = Arquivo._validar_tamanho(
            tamanho_bytes
        )

        if avaliacao_id is not None:
            avaliacao_id = Arquivo._validar_id(
                avaliacao_id, "ID da avaliação"
            )

        try:
            with transacao() as conn:
                Arquivo.validar_paciente(
                    conn, paciente_id
                )

                Arquivo.validar_avaliacao(
                    conn, avaliacao_id, paciente_id
                )

                cursor = conn.execute(
                    """
                    INSERT INTO arquivos_pacientes (
                        paciente_id,
                        avaliacao_id,
                        nome_original,
                        caminho_arquivo,
                        tamanho_bytes
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        paciente_id,
                        avaliacao_id,
                        nome_original,
                        caminho_arquivo,
                        tamanho_bytes,
                    ),
                )

                return cursor.lastrowid

        except sqlite3.IntegrityError as erro:
            raise ValueError(
                "Não foi possível cadastrar o arquivo."
            ) from erro

    @staticmethod
    def buscar_por_id(arquivo_id):
        """Busca um arquivo pelo identificador."""

        arquivo_id = Arquivo._validar_id(
            arquivo_id, "ID do arquivo"
        )

        conn = conectar()

        try:
            arquivo = conn.execute(
                f"""
                SELECT {Arquivo.COLUNAS}
                FROM arquivos_pacientes
                WHERE id = ?
                """,
                (arquivo_id,),
            ).fetchone()

            return dict(arquivo) if arquivo else None

        finally:
            conn.close()

    # Compatibilidade com o nome antigo.
    buscar_po_id = buscar_por_id

    @staticmethod
    def listar_por_paciente(paciente_id):
        """Lista os arquivos registrados para um paciente."""

        paciente_id = Arquivo._validar_id(
            paciente_id, "ID do paciente"
        )

        conn = conectar()

        try:
            arquivos = conn.execute(
                f"""
                SELECT {Arquivo.COLUNAS}
                FROM arquivos_pacientes
                WHERE paciente_id = ?
                ORDER BY criado_em DESC, id DESC
                """,
                (paciente_id,),
            ).fetchall()

            return [
                dict(arquivo)
                for arquivo in arquivos
            ]

        finally:
            conn.close()

    @staticmethod
    def listar_por_avaliacao(avaliacao_id):
        """Lista arquivos vinculados a uma avaliação."""

        avaliacao_id = Arquivo._validar_id(
            avaliacao_id, "ID da avaliação"
        )

        conn = conectar()

        try:
            arquivos = conn.execute(
                f"""
                SELECT {Arquivo.COLUNAS}
                FROM arquivos_pacientes
                WHERE avaliacao_id = ?
                ORDER BY criado_em DESC, id DESC
                """,
                (avaliacao_id,),
            ).fetchall()

            return [
                dict(arquivo)
                for arquivo in arquivos
            ]

        finally:
            conn.close()

    # Compatibilidade com o nome antigo.
    listar_poe_avaliacao = listar_por_avaliacao

    @staticmethod
    def excluir(arquivo_id):
        """
        Exclui somente o registro do arquivo no banco de dados.
        Não remove o arquivo físico do armazenamento.
        """

        arquivo_id = Arquivo._validar_id(
            arquivo_id, "ID do arquivo"
        )

        with transacao() as conn:
            cursor = conn.execute(
                """
                DELETE FROM arquivos_pacientes
                WHERE id = ?
                """,
                (arquivo_id,),
            )

            if cursor.rowcount == 0:
                raise ValueError("Arquivo não encontrado.")
