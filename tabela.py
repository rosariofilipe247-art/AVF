
import math


class Tabela:

    REFERENCIA_IMC_ADULTO = (
        {"minimo": 0, "maximo": 18.5, "classificacao": "Abaixo do peso"},
        {"minimo": 18.5, "maximo": 25, "classificacao": "Peso adequado"},
        {"minimo": 25, "maximo": 30, "classificacao": "Sobrepeso"},
        {"minimo": 30, "maximo": 35, "classificacao": "Obesidade grau I"},
        {"minimo": 35, "maximo": 40, "classificacao": "Obesidade grau II"},
        {"minimo": 40, "maximo": None, "classificacao": "Obesidade grau III"},
    )

    LIMITES_ALERTA = {
        "peso_kg": {"minimo": 30.0, "maximo": 300.0},
        "altura_m": {"minimo": 1.20, "maximo": 2.20},
    }

    @staticmethod
    def _validar_numero(valor, campo):
        if isinstance(valor, bool):
            raise ValueError(f"O campo '{campo}' deve ser numérico.")

        try:
            if isinstance(valor, str):
                valor = valor.strip().replace(",", ".")

            numero = float(valor)

        except (TypeError, ValueError):
            raise ValueError(
                f"Informe um valor numérico válido para '{campo}'."
            )

        if not math.isfinite(numero):
            raise ValueError(
                f"O campo '{campo}' possui um valor inválido."
            )

        if numero <= 0:
            raise ValueError(
                f"O campo '{campo}' deve ser maior que zero."
            )

        return numero

    @staticmethod
    def _validar_idade(idade):
        if (
            isinstance(idade, bool)
            or not isinstance(idade, int)
            or idade < 0
        ):
            raise ValueError(
                "A idade deve ser informada em anos completos."
            )

        if idade < 18:
            raise ValueError(
                "Esta classificação de IMC é destinada a adultos "
                "a partir de 18 anos. Crianças e adolescentes precisam "
                "de referências específicas."
            )

        return idade

    @staticmethod
    def _verificar_alertas(peso, altura):
        """Gera alertas informativos sem bloquear o registro."""

        alertas = []

        limites_peso = Tabela.LIMITES_ALERTA["peso_kg"]

        if (
            peso < limites_peso["minimo"]
            or peso > limites_peso["maximo"]
        ):
            alertas.append(
                f"Peso atípico ({peso} kg): fora da faixa habitual "
                f"({limites_peso['minimo']} kg a "
                f"{limites_peso['maximo']} kg)."
            )

        limites_altura = Tabela.LIMITES_ALERTA["altura_m"]

        if (
            altura < limites_altura["minimo"]
            or altura > limites_altura["maximo"]
        ):
            alertas.append(
                f"Altura atípica ({altura} m): fora da faixa habitual "
                f"({limites_altura['minimo']} m a "
                f"{limites_altura['maximo']} m). "
                "Verifique se o valor foi informado em metros."
            )

        return alertas

    @staticmethod
    def listar_classificacoes_imc():
        """Retorna as classificações de IMC para adultos."""

        return [
            dict(item)
            for item in Tabela.REFERENCIA_IMC_ADULTO
        ]

    @staticmethod
    def calcular_imc(peso_kg, altura_m, idade):
        """
        Calcula o IMC de adultos e sinaliza valores atípicos.

        Peso: quilogramas.
        Altura: metros.
        Idade: anos completos.
        """

        peso = Tabela._validar_numero(peso_kg, "peso")
        altura = Tabela._validar_numero(altura_m, "altura")
        idade = Tabela._validar_idade(idade)

        imc = peso / (altura ** 2)
        classificacao = Tabela.classificar_imc(imc)
        alertas = Tabela._verificar_alertas(peso, altura)

        return {
            "idade": idade,
            "peso_kg": peso,
            "altura_m": altura,
            "imc": round(imc, 2),
            "classificacao": classificacao,
            "alertas": alertas,
        }

    @staticmethod
    def classificar_imc(imc):
        """Identifica a classificação correspondente ao IMC."""

        imc = Tabela._validar_numero(imc, "IMC")

        for faixa in Tabela.REFERENCIA_IMC_ADULTO:
            minimo = faixa["minimo"]
            maximo = faixa["maximo"]

            if imc >= minimo and (
                maximo is None or imc < maximo
            ):
                return faixa["classificacao"]

        raise ValueError(
            "Não foi possível classificar o IMC."
        )
