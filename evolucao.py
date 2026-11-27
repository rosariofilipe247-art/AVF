
from datetime import datetime
import math


class Evolucao:

    CAMPOS_PADRAO = (
        "peso_kg",
        "altura_m",
        "imc",
        "percentual_gordura",
        "massa_magra_kg",
        "pescoco_cm",
        "ombros_cm",
        "torax_cm",
        "cintura_cm",
        "abdomen_cm",
        "quadril_cm",
        "braco_direito_cm",
        "braco_esquerdo_cm",
        "antebraco_direito_cm",
        "antebraco_esquerdo_cm",
        "coxa_direita_cm",
        "coxa_esquerda_cm",
        "panturrilha_direita_cm",
        "panturrilha_esquerda_cm",

        # Campos antigos mantidos por compatibilidade
        "braco_cm",
        "coxa_cm",
    )

    ROTULOS_MEDIDAS = {
        "peso_kg": "Peso (kg)",
        "altura_m": "Altura (m)",
        "imc": "IMC (kg/m²)",
        "percentual_gordura": "Percentual de gordura (%)",
        "massa_magra_kg": "Massa magra (kg)",
        "pescoco_cm": "Pescoço (cm)",
        "ombros_cm": "Ombros (cm)",
        "torax_cm": "Tórax / Peitoral (cm)",
        "cintura_cm": "Cintura (cm)",
        "quadril_cm": "Quadril (cm)",
        "abdomen_cm": "Abdômen (cm)",
        "braco_direito_cm": "Braço direito (cm)",
        "braco_esquerdo_cm": "Braço esquerdo (cm)",
        "antebraco_direito_cm": "Antebraço direito (cm)",
        "antebraco_esquerdo_cm": "Antebraço esquerdo (cm)",
        "coxa_direita_cm": "Coxa direita (cm)",
        "coxa_esquerda_cm": "Coxa esquerda (cm)",
        "panturrilha_direita_cm": "Panturrilha direita (cm)",
        "panturrilha_esquerda_cm": "Panturrilha esquerda (cm)",

        # Rótulos antigos
        "braco_cm": "Braço (cm)",
        "coxa_cm": "Coxa (cm)",
    }

    @staticmethod
    def obter_rotulo(campo):
        """Retorna o nome amigável da medida para exibição."""
        if not isinstance(campo, str):
            return str(campo)

        campo = campo.strip()
        return Evolucao.ROTULOS_MEDIDAS.get(campo, campo)

    @staticmethod
    def _validar_registro(registro):
        if not isinstance(registro, dict):
            raise ValueError(
                "Cada avaliação deve ser representada por um dicionário."
            )

        return registro

    @staticmethod
    def _validar_data(data):
        if not isinstance(data, str) or not data.strip():
            raise ValueError("A data da avaliação é obrigatória.")

        data = data.strip()

        try:
            data_obj = datetime.strptime(data, "%Y-%m-%d").date()
        except ValueError as erro:
            raise ValueError(
                "Data inválida. Utilize o formato AAAA-MM-DD."
            ) from erro

        if data_obj.isoformat() != data:
            raise ValueError("Utilize exatamente o formato AAAA-MM-DD.")

        return data_obj

    @staticmethod
    def _validar_valor(valor, campo):
        if isinstance(valor, bool):
            raise ValueError(
                f"O valor de '{campo}' deve ser numérico."
            )

        try:
            if isinstance(valor, str):
                valor = valor.strip().replace(",", ".")

            numero = float(valor)

        except (TypeError, ValueError) as erro:
            raise ValueError(
                f"Informe um valor numérico válido para '{campo}'."
            ) from erro

        if not math.isfinite(numero) or numero <= 0:
            raise ValueError(
                f"O valor de '{campo}' deve ser maior que zero."
            )

        return numero

    @staticmethod
    def calcular_variacao(
        valor_anterior,
        valor_atual,
        campo="medida"
    ):
        anterior = Evolucao._validar_valor(
            valor_anterior, campo
        )

        atual = Evolucao._validar_valor(
            valor_atual, campo
        )

        diferenca = atual - anterior
        percentual = (diferenca / anterior) * 100

        if diferenca > 0:
            tendencia = "Aumentou"
        elif diferenca < 0:
            tendencia = "Diminuiu"
        else:
            tendencia = "Permaneceu igual"

        return {
            "campo": campo,
            "rotulo": Evolucao.obter_rotulo(campo),
            "valor_anterior": anterior,
            "valor_atual": atual,
            "diferenca": round(diferenca, 2),
            "variacao_percentual": round(percentual, 2),
            "tendencia": tendencia,
        }

    @staticmethod
    def comparar_avaliacoes(
        avaliacao_anterior,
        avaliacao_atual,
        campos=None
    ):
        anterior = Evolucao._validar_registro(
            avaliacao_anterior
        )

        atual = Evolucao._validar_registro(
            avaliacao_atual
        )

        data_anterior = Evolucao._validar_data(
            anterior.get("data_avaliacao")
        )

        data_atual = Evolucao._validar_data(
            atual.get("data_avaliacao")
        )

        if data_atual < data_anterior:
            raise ValueError(
                "A avaliação atual não pode ser anterior "
                "à avaliação de referência."
            )

        if campos is None:
            campos = Evolucao.CAMPOS_PADRAO

        if not isinstance(campos, (list, tuple)) or not campos:
            raise ValueError(
                "Informe uma lista válida de campos para comparação."
            )

        resultado = {
            "data_anterior": data_anterior.isoformat(),
            "data_atual": data_atual.isoformat(),
            "medidas": {},
        }

        for campo in campos:
            if not isinstance(campo, str) or not campo.strip():
                raise ValueError("Nome de campo inválido.")

            campo = campo.strip()

            valor_anterior = anterior.get(campo)
            valor_atual = atual.get(campo)

            if valor_anterior is None or valor_atual is None:
                continue

            resultado["medidas"][campo] = (
                Evolucao.calcular_variacao(
                    valor_anterior,
                    valor_atual,
                    campo
                )
            )

        return resultado

    @staticmethod
    def gerar_historico(registros, campo):
        """
        Organiza cronologicamente os valores de uma medida.

        Cada registro deve conter:
        - data_avaliacao
        - o campo solicitado

        Retorna os valores e suas variações em relação
        ao registro anterior.
        """

        if not isinstance(registros, (list, tuple)):
            raise ValueError(
                "Informe uma lista de avaliações."
            )

        if not isinstance(campo, str) or not campo.strip():
            raise ValueError(
                "Informe o nome da medida."
            )

        campo = campo.strip()
        historico = []

        for registro in registros:
            registro = Evolucao._validar_registro(registro)

            valor = registro.get(campo)

            if valor is None:
                continue

            data = Evolucao._validar_data(
                registro.get("data_avaliacao")
            )

            valor = Evolucao._validar_valor(
                valor,
                campo
            )

            historico.append({
                "data_avaliacao": data.isoformat(),
                "valor": valor,
                "_data_ordenacao": data,
            })

        historico.sort(
            key=lambda item: item["_data_ordenacao"]
        )

        resultado = []
        valor_anterior = None

        for item in historico:
            entrada = {
                "data_avaliacao": item["data_avaliacao"],
                "valor": item["valor"],
                "diferenca": None,
                "variacao_percentual": None,
                "tendencia": "Primeiro registro",
            }

            if valor_anterior is not None:
                variacao = Evolucao.calcular_variacao(
                    valor_anterior,
                    item["valor"],
                    campo
                )

                entrada.update({
                    "diferenca": variacao["diferenca"],
                    "variacao_percentual": (
                        variacao["variacao_percentual"]
                    ),
                    "tendencia": variacao["tendencia"],
                })

            resultado.append(entrada)
            valor_anterior = item["valor"]

        return resultado
