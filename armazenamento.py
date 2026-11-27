
import hashlib
import mimetypes
import os
import re
import uuid
from pathlib import Path

from config import Config


class Armazenamento:
    """
    Gerencia o armazenamento físico e privado dos arquivos enviados ao
    NutriCare.

    Este módulo não grava informações no banco de dados.
    O registro dos arquivos é responsabilidade de models/arquivo.py.
    """

    DIRETORIO_BASE = Path(
        getattr(
            Config,
            "UPLOAD_DIR",
            Path(__file__).resolve().parent.parent / "uploads",
        )
    )

    TAMANHO_MAXIMO = int(
        getattr(Config, "MAX_UPLOAD_SIZE", 10 * 1024 * 1024)
    )

    EXTENSOES_PERMITIDAS = {
        ".pdf",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".doc",
        ".docx",
        ".xls",
        ".xlsx",
    }

    CATEGORIAS_PERMITIDAS = {
        "exames",
        "laudos",
        "documentos",
        "imagens",
        "outros",
    }

    MAPA_CATEGORIAS = {
        "exame": "exames",
        "exames": "exames",
        "laudo": "laudos",
        "laudos": "laudos",
        "documento": "documentos",
        "documentos": "documentos",
        "imagem": "imagens",
        "imagens": "imagens",
        "fotografia": "imagens",
        "fotografias": "imagens",
        "outro": "outros",
        "outros": "outros",
    }

    @staticmethod
    def _validar_id(valor, campo="ID"):
        if isinstance(valor, bool):
            raise ValueError(f"{campo} inválido.")

        try:
            numero = int(valor)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"{campo} inválido.")

        if numero <= 0 or str(numero) != str(valor).strip():
            raise ValueError(f"{campo} inválido.")

        return numero

    @staticmethod
    def _validar_nome(nome):
        if not isinstance(nome, str):
            raise ValueError("Nome do arquivo inválido.")

        nome = nome.strip()

        if not nome:
            raise ValueError("Informe o nome do arquivo.")

        if len(nome) > 255:
            raise ValueError("O nome do arquivo é muito longo.")

        nome = nome.replace("\\", "/").split("/")[-1]
        nome = re.sub(r"[\x00-\x1f]", "", nome)

        if nome in ("", ".", ".."):
            raise ValueError("Nome do arquivo inválido.")

        return nome

    @classmethod
    def _validar_categoria(cls, categoria):
        if categoria is None:
            return "outros"

        if not isinstance(categoria, str):
            raise ValueError("Categoria inválida.")

        chave = categoria.strip().lower()
        categoria_normalizada = cls.MAPA_CATEGORIAS.get(chave)

        if (
            not categoria_normalizada
            or categoria_normalizada not in cls.CATEGORIAS_PERMITIDAS
        ):
            raise ValueError("Categoria de arquivo não permitida.")

        return categoria_normalizada

    @classmethod
    def _validar_extensao(cls, nome):
        extensao = Path(nome).suffix.lower()

        if extensao not in cls.EXTENSOES_PERMITIDAS:
            raise ValueError("Formato de arquivo não permitido.")

        return extensao

    @classmethod
    def _validar_conteudo(cls, conteudo):
        if not isinstance(conteudo, (bytes, bytearray)):
            raise ValueError(
                "O conteúdo do arquivo precisa estar em formato binário."
            )

        if not conteudo:
            raise ValueError("O arquivo está vazio.")

        if len(conteudo) > cls.TAMANHO_MAXIMO:
            limite_mb = cls.TAMANHO_MAXIMO // (1024 * 1024)
            raise ValueError(
                f"O arquivo ultrapassa o limite de {limite_mb} MB."
            )

        return bytes(conteudo)

    @classmethod
    def _obter_diretorio_paciente(cls, paciente_id, categoria="outros"):
        paciente_id = cls._validar_id(
            paciente_id,
            "ID do paciente",
        )

        categoria = cls._validar_categoria(categoria)

        raiz = cls.DIRETORIO_BASE.resolve()

        diretorio = (
            raiz / f"paciente_{paciente_id}" / categoria
        ).resolve()

        if raiz not in diretorio.parents:
            raise ValueError("Caminho de armazenamento inválido.")

        return diretorio

    @classmethod
    def _resolver_caminho(cls, caminho_relativo):
        if not isinstance(caminho_relativo, str):
            raise ValueError("Caminho do arquivo inválido.")

        caminho_relativo = caminho_relativo.strip()

        if not caminho_relativo:
            raise ValueError("Caminho do arquivo não informado.")

        caminho = Path(caminho_relativo)

        if caminho.is_absolute():
            raise ValueError("Caminho absoluto não permitido.")

        raiz = cls.DIRETORIO_BASE.resolve()
        destino = (raiz / caminho).resolve()

        if destino == raiz or raiz not in destino.parents:
            raise ValueError("Acesso ao caminho não permitido.")

        return destino

    @classmethod
    def salvar_arquivo(
        cls,
        conteudo,
        nome_original,
        paciente_id,
        categoria="outros",
    ):
        """
        Salva um arquivo na pasta privada do paciente.

        Utiliza escrita atômica para evitar arquivos incompletos.

        Retorna:
        - nome_original
        - caminho_relativo
        - tamanho_bytes
        - tipo_mime
        - hash_sha256
        """

        paciente_id = cls._validar_id(
            paciente_id,
            "ID do paciente",
        )

        nome_original = cls._validar_nome(nome_original)
        conteudo = cls._validar_conteudo(conteudo)
        extensao = cls._validar_extensao(nome_original)
        categoria = cls._validar_categoria(categoria)

        diretorio = cls._obter_diretorio_paciente(
            paciente_id,
            categoria,
        )

        diretorio.mkdir(parents=True, exist_ok=True)

        raiz = cls.DIRETORIO_BASE.resolve()

        nome_interno = f"{uuid.uuid4().hex}{extensao}"
        destino = (diretorio / nome_interno).resolve()

        if raiz not in destino.parents:
            raise ValueError("Destino de armazenamento inválido.")

        temporario = destino.with_name(
            f".{destino.name}.tmp"
        )

        try:
            with open(temporario, "xb") as arquivo:
                arquivo.write(conteudo)
                arquivo.flush()
                os.fsync(arquivo.fileno())

            os.replace(temporario, destino)

        except Exception:
            if temporario.exists():
                temporario.unlink()

            raise

        # Os metadados são preparados somente após o salvamento.
        caminho_relativo = destino.relative_to(raiz).as_posix()

        tipo_mime = (
            mimetypes.guess_type(nome_original)[0]
            or "application/octet-stream"
        )

        hash_sha256 = hashlib.sha256(conteudo).hexdigest()

        return {
            "nome_original": nome_original,
            "caminho_relativo": caminho_relativo,
            "tamanho_bytes": len(conteudo),
            "tipo_mime": tipo_mime,
            "hash_sha256": hash_sha256,
        }

    @classmethod
    def ler_arquivo(cls, caminho_relativo):
        """Retorna o conteúdo binário de um arquivo armazenado."""

        caminho = cls._resolver_caminho(caminho_relativo)

        if not caminho.is_file():
            raise FileNotFoundError(
                "Arquivo não encontrado no armazenamento."
            )

        return caminho.read_bytes()

    @classmethod
    def arquivo_existe(cls, caminho_relativo):
        """Verifica se o arquivo existe no armazenamento."""

        caminho = cls._resolver_caminho(caminho_relativo)

        return caminho.is_file()

    @classmethod
    def calcular_hash(cls, caminho_relativo):
        """Calcula o hash SHA-256 de um arquivo armazenado."""

        conteudo = cls.ler_arquivo(caminho_relativo)

        return hashlib.sha256(conteudo).hexdigest()

    @classmethod
    def excluir_arquivo(cls, caminho_relativo):
        """
        Exclui somente o arquivo indicado.
        Não remove diretórios de pacientes.
        """

        caminho = cls._resolver_caminho(caminho_relativo)

        if not caminho.is_file():
            return False

        caminho.unlink()

        return True

    @classmethod
    def obter_tamanho(cls, caminho_relativo):
        """Retorna o tamanho do arquivo em bytes."""

        caminho = cls._resolver_caminho(caminho_relativo)

        if not caminho.is_file():
            raise FileNotFoundError(
                "Arquivo não encontrado."
            )

        return caminho.stat().st_size
