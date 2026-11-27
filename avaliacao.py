
import sqlite3

from database import conectar


class Avaliacao:

    TABELA = "avaliacoes"

    COLUNAS_MEDIDAS = {
        "peso_kg": "REAL",
        "altura_m": "REAL",
        "imc": "REAL",
        "percentual_gordura": "REAL",
        "massa_magra_kg": "REAL",
        "pescoco_cm": "REAL",
        "ombros_cm": "REAL",
        "torax_cm": "REAL",
        "cintura_cm": "REAL",
        "abdomen_cm": "REAL",
        "quadril_cm": "REAL",
        "braco_direito_cm": "REAL",
        "braco_esquerdo_cm": "REAL",
        "antebraco_direito_cm": "REAL",
        "antebraco_esquerdo_cm": "REAL",
        "coxa_direita_cm": "REAL",
        "coxa_esquerda_cm": "REAL",
        "panturrilha_direita_cm": "REAL",
        "panturrilha_esquerda_cm": "REAL",
    }

    COLUNAS_SEGURAS = (
        "id",
        "paciente_id",
        "nutricionista_id",
        "data_avaliacao",
        "estado",
        "observacoes",
        "criado_em",
        "atualizado_em",
        *COLUNAS_MEDIDAS.keys(),
    )

    @staticmethod
    def _converter_numero(valor):
        """Converte números digitados com vírgula ou ponto."""

        if valor is None or valor == "":
            return None

        if isinstance(valor, str):
            valor = valor.strip().replace(",", ".")

        try:
            numero = float(valor)

            if numero < 0:
                raise ValueError(
                    "Os valores das medidas não podem ser negativos."
                )

            return numero

        except (ValueError, TypeError) as erro:
            raise ValueError(
                f"Valor numérico inválido: {valor}"
            ) from erro

    @classmethod
    def _preparar_medidas(cls, medidas):
        resultado = {}

        for campo in cls.COLUNAS_MEDIDAS:
            resultado[campo] = cls._converter_numero(
                medidas.get(campo)
            )

        peso = resultado["peso_kg"]
        altura = resultado["altura_m"]

        if peso is not None and altura is not None:
            if altura <= 0:
                raise ValueError(
                    "A altura deve ser maior que zero."
                )

            resultado["imc"] = round(
                peso / (altura ** 2), 2
            )
        else:
            resultado["imc"] = None

        return resultado

    @classmethod
    def _garantir_colunas(cls, conexao):
        """Adiciona novas colunas sem apagar dados existentes."""

        cursor = conexao.cursor()

        cursor.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (cls.TABELA,)
        )

        if cursor.fetchone() is None:
            raise RuntimeError(
                "A tabela avaliacoes não existe no banco de dados."
            )

        cursor.execute(
            f"PRAGMA table_info({cls.TABELA})"
        )

        existentes = {
            linha[1] for linha in cursor.fetchall()
        }

        obrigatorias = {
            "id",
            "paciente_id",
            "nutricionista_id",
            "data_avaliacao",
            "estado",
            "observacoes",
        }

        faltando = obrigatorias - existentes

        if faltando:
            raise RuntimeError(
                "A estrutura da tabela avaliacoes está incompleta: "
                + ", ".join(sorted(faltando))
            )

        for campo, tipo in cls.COLUNAS_MEDIDAS.items():
            if campo not in existentes:
                cursor.execute(
                    f"""
                    ALTER TABLE {cls.TABELA}
                    ADD COLUMN {campo} {tipo}
                    """
                )

    @classmethod
    def _abrir_conexao(cls):
        conexao = conectar()
        cls._garantir_colunas(conexao)
        return conexao

    @staticmethod
    def _adicionar_atualizacao_timestamp(campos, valores, colunas):
        """Atualiza a data de modificação quando a coluna existe."""

        if "atualizado_em" in colunas:
            campos.append(
                "atualizado_em = CURRENT_TIMESTAMP"
            )

    @classmethod
    def cadastrar(
        cls,
        paciente_id,
        nutricionista_id,
        data_avaliacao,
        observacoes="",
        **medidas
    ):
        conexao = cls._abrir_conexao()

        try:
            dados = cls._preparar_medidas(medidas)

            campos = [
                "paciente_id",
                "nutricionista_id",
                "data_avaliacao",
                "estado",
                "observacoes",
                *dados.keys(),
            ]

            valores = [
                paciente_id,
                nutricionista_id,
                data_avaliacao,
                "RASCUNHO",
                observacoes,
                *dados.values(),
            ]

            placeholders = ", ".join(
                ["?"] * len(campos)
            )

            sql = (
                f"INSERT INTO {cls.TABELA} "
                f"({', '.join(campos)}) "
                f"VALUES ({placeholders})"
            )

            cursor = conexao.cursor()
            cursor.execute(sql, valores)

            novo_id = cursor.lastrowid
            conexao.commit()

            return novo_id

        except Exception:
            conexao.rollback()
            raise

        finally:
            conexao.close()

    @classmethod
    def atualizar(
        cls,
        avaliacao_id,
        data_avaliacao,
        observacoes="",
        nutricionista_id=None,
        **medidas
    ):
        """
        Atualiza uma avaliação em rascunho ou finalizada.

        Quando nutricionista_id é informado, a atualização
        fica restrita às avaliações daquela nutricionista.
        """

        conexao = cls._abrir_conexao()

        try:
            dados = cls._preparar_medidas(medidas)

            campos = [
                "data_avaliacao = ?",
                "observacoes = ?",
            ]

            valores = [
                data_avaliacao,
                observacoes,
            ]

            for campo, valor in dados.items():
                campos.append(f"{campo} = ?")
                valores.append(valor)

            cursor = conexao.cursor()

            cursor.execute(
                f"PRAGMA table_info({cls.TABELA})"
            )

            colunas = {
                linha[1] for linha in cursor.fetchall()
            }

            cls._adicionar_atualizacao_timestamp(
                campos, valores, colunas
            )

            sql = f"""
                UPDATE {cls.TABELA}
                SET {", ".join(campos)}
                WHERE id = ?
                AND estado IN ('RASCUNHO', 'FINALIZADA')
            """

            valores.append(avaliacao_id)

            if nutricionista_id is not None:
                sql += " AND nutricionista_id = ?"
                valores.append(nutricionista_id)

            cursor.execute(sql, valores)

            conexao.commit()

            return cursor.rowcount > 0

        except Exception:
            conexao.rollback()
            raise

        finally:
            conexao.close()

    @classmethod
    def excluir(cls, avaliacao_id, nutricionista_id):
        """
        Exclui definitivamente uma avaliação pertencente
        à nutricionista informada.
        """

        if nutricionista_id is None:
            raise ValueError(
                "A nutricionista responsável deve ser informada."
            )

        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"""
                DELETE FROM {cls.TABELA}
                WHERE id = ?
                AND nutricionista_id = ?
                """,
                (avaliacao_id, nutricionista_id)
            )

            conexao.commit()

            return cursor.rowcount > 0

        except Exception:
            conexao.rollback()
            raise

        finally:
            conexao.close()

    @classmethod
    def buscar_por_id(cls, avaliacao_id):
        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"""
                SELECT *
                FROM {cls.TABELA}
                WHERE id = ?
                """,
                (avaliacao_id,)
            )

            resultado = cursor.fetchone()

            if resultado is None:
                return None

            colunas = [
                item[0] for item in cursor.description
            ]

            return dict(zip(colunas, resultado))

        finally:
            conexao.close()

    @classmethod
    def listar(
        cls,
        nutricionista_id=None,
        busca=None,
        estado=None,
        paciente_id=None,
        **kwargs
    ):
        conexao = cls._abrir_conexao()

        try:
            sql = f"""
                SELECT *
                FROM {cls.TABELA}
                WHERE 1 = 1
            """

            parametros = []

            if nutricionista_id is not None:
                sql += " AND nutricionista_id = ?"
                parametros.append(nutricionista_id)

            if paciente_id is not None:
                sql += " AND paciente_id = ?"
                parametros.append(paciente_id)

            if estado and estado != "TODOS":
                sql += " AND estado = ?"
                parametros.append(estado)

            sql += """
                ORDER BY data_avaliacao DESC, id DESC
            """

            cursor = conexao.cursor()
            cursor.execute(sql, parametros)

            colunas = [
                item[0] for item in cursor.description
            ]

            resultados = [
                dict(zip(colunas, linha))
                for linha in cursor.fetchall()
            ]

            if busca:
                termo = str(busca).lower()

                resultados = [
                    item for item in resultados
                    if termo in str(
                        item.get("observacoes") or ""
                    ).lower()
                ]

            return resultados

        finally:
            conexao.close()

    @classmethod
    def listar_por_paciente(cls, paciente_id):
        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"""
                SELECT *
                FROM {cls.TABELA}
                WHERE paciente_id = ?
                ORDER BY data_avaliacao DESC, id DESC
                """,
                (paciente_id,)
            )

            colunas = [
                item[0] for item in cursor.description
            ]

            return [
                dict(zip(colunas, linha))
                for linha in cursor.fetchall()
            ]

        finally:
            conexao.close()

    @classmethod
    def listar_para_paciente(cls, paciente_id):
        """Lista somente avaliações finalizadas do paciente."""

        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"""
                SELECT *
                FROM {cls.TABELA}
                WHERE paciente_id = ?
                AND estado = 'FINALIZADA'
                ORDER BY data_avaliacao DESC, id DESC
                """,
                (paciente_id,)
            )

            colunas = [
                item[0] for item in cursor.description
            ]

            return [
                dict(zip(colunas, linha))
                for linha in cursor.fetchall()
            ]

        finally:
            conexao.close()

    @classmethod
    def finalizar(cls, avaliacao_id):
        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"PRAGMA table_info({cls.TABELA})"
            )

            colunas = {
                linha[1] for linha in cursor.fetchall()
            }

            campos = ["estado = 'FINALIZADA'"]
            valores = []

            cls._adicionar_atualizacao_timestamp(
                campos, valores, colunas
            )

            cursor.execute(
                f"""
                UPDATE {cls.TABELA}
                SET {", ".join(campos)}
                WHERE id = ?
                AND estado = 'RASCUNHO'
                """,
                (avaliacao_id,)
            )

            conexao.commit()

            return cursor.rowcount > 0

        except Exception:
            conexao.rollback()
            raise

        finally:
            conexao.close()

    @classmethod
    def cancelar(cls, avaliacao_id):
        conexao = cls._abrir_conexao()

        try:
            cursor = conexao.cursor()

            cursor.execute(
                f"PRAGMA table_info({cls.TABELA})"
            )

            colunas = {
                linha[1] for linha in cursor.fetchall()
            }

            campos = ["estado = 'CANCELADA'"]
            valores = []

            cls._adicionar_atualizacao_timestamp(
                campos, valores, colunas
            )

            cursor.execute(
                f"""
                UPDATE {cls.TABELA}
                SET {", ".join(campos)}
                WHERE id = ?
                AND estado = 'RASCUNHO'
                """,
                (avaliacao_id,)
            )

            conexao.commit()

            return cursor.rowcount > 0

        except Exception:
            conexao.rollback()
            raise

        finally:
            conexao.close()
