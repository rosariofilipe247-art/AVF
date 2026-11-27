from datetime import date, datetime
import math

class Calculos:
    """Centraliza os cálculos nutricionais utilizados pelo NutriCare. Os resultados são estimativas de apoio ao nutricionista. A interpretação e a definição das condutas devem ser realizadas pelo profissional responsável."""
  
    FATORES_ATIVIDADE = {
        "sedentario": 1.2,
        "leve": 1.375,
        "moderado": 1.55,
        "alto": 1.725,
        "muito_alto": 1.9,
     }
    
    MAPA_SEXO = {
        "m": "masculino",
        "masc": "masculino",
        "masculino": "masculino",
        "f": "feminino",
        "fem": "feminino",
        "feminino": "feminino",
    }

 
    @staticmethod
    def _numero(valor, campo):
        if isinstance(valor, bool) or valor is None:
            raise ValueError(f"{campo} inválido.")
        
        try:
            numero =  float(str(valor).replace(",", ".").strip())
 
        except (TypeError, ValueError):
            raise ValueError(f"{campo} deve ser numérico.")
        
        if not math.isfinite(numero):
            raise ValueError(f"{campo} deve ser um número válido.")

        return numero
 
    
    @classmethod
    def _validar_peso(cls, peso):
        peso = cls._numero(peso, "Peso")
        
        if not 20 <= peso <= 500:
            raise ValueError("Peso deve estar entre 20 e 500 kg.")
        
        return peso
 
 
    @classmethod
    def _validar_altura(cls, altura):
        altura = cls._numero(altura, "Altura")
 
        if 50 <= altura <= 250:
            altura = altura / 100.0

        if not 0.5 <= altura <= 2.5:
            raise ValueError("Altura deve estar entre 0,5 e 2,5 metros.")
 
        return altura
 
 
    @classmethod
    def _validar_idade(cls, idade):
        if isinstance(idade, bool):
            raise ValueError("Idade inválida.")
 
        try:
            idade = int(idade)
        
        except (TypeError, ValueError):
            raise ValueError("Idade deve ser um número inteiro.")
 
        if idade < 1 or idade > 120:
            raise ValueError("Idade deve estar entre 1 e 120 anos.")
 
        return idade
    
    
    @classmethod
    def _validar_sexo(cls, sexo):
        if not isinstance(sexo, str):
            raise ValueError("Informe o sexo utilizado no cálculo.")
 
        chave = sexo.strip().lower()
        sexo_normalizado = cls.MAPA_SEXO.get(chave)
 
        if not sexo_normalizado:
            raise ValueError("Sexo deve ser 'masculino' ('M') ou 'feminino' ('F').")
 
        return sexo_normalizado
 
 
    @staticmethod
    def _arredondar(valor):
        return round(float(valor), 2)
 
 
    @classmethod
    def calcular_idade(cls, data_nascimento, data_referencia=None):
        """Calcula a idade em anos completos a partir da data de nascimento(aceita date, datetime ou string nos formatos YYYY-MM-DD ou DD/MM/YYYY)."""
 
        if isinstance(data_nascimento, datetime):
            nasc = data_nascimento.date()
 
        elif isinstance(data_nascimento, date):
            nasc = data_nascimento
 
        elif isinstance(data_nascimento, str):
            texto = data_nascimento.strip()
            nasc = None
 
            for formato in ("%Y-%m-%d", "%d/%m/%Y"):
                
                try:
                    nasc = datetime.strptime(texto, formato).date()
                    break

                except ValueError:
                    continue
            if nasc is None:
                raise ValueError("Data de nascimento inválida. Use AAAA-MM-DD ou DD/MM/AAAA.")

        else:
            raise ValueError("Data de nascimento inválida.")
 
        if data_referencia is None:
            ref = date.today()
 
        elif isinstance(data_referencia, datetime):
            ref = data_referencia.date()

        elif isinstance(data_referencia, date):
            ref = data_referencia

        else:
            raise ValueError("Data de referência inválida.")
    
        if nasc > ref:
            raise ValueError("A data de nascimento não pode ser futura.")
 
        idade = ref.year - nasc.year - ((ref.month, ref.day) < (nasc.month, nasc.day))
        return cls._validar_idade(idade)
 
 
    @classmethod
    def calcular_imc(cls, peso, altura):
        """Calcula o Índice de Massa Corporal. Peso em kg. Altura em metros (ou centímetros)."""
        peso = cls._validar_peso(peso)
        altura = cls._validar_altura(altura)
        imc = peso / (altura ** 2)
 
        if imc < 18.5:
            classificacao = "Abaixo do peso"
 
        elif imc < 25:
            classificacao = "Peso adequado"
 
        elif imc < 30:
            classificacao = "Sobrepeso"
 
        elif imc < 35:
            classificacao = "Obesidade grau I"
 
        elif imc < 40:
            classificacao = "Obesidade grau II"
 
        else:
            classificacao = "Obesidade grau III"
 
        return {
            "imc": cls._arredondar(imc),
            "altura_m": cls._arredondar(altura),
            "classificacao": classificacao,
        }
 


    @classmethod
    def calcular_tmb(cls, peso, altura, idade, sexo):
        """Calcula a Taxa Metabólica Basal pela equação de Mifflin-St Jeor. Peso em kg. Altura em metros (ou cm). Idade em anos."""
        peso = cls._validar_peso(peso)
        altura = cls._validar_altura(altura)
        idade = cls._validar_idade(idade)
        sexo = cls._validar_sexo(sexo)
        altura_cm = altura * 100
 
        if sexo == "masculino":
            tmb = (10 * peso) + (6.25 * altura_cm) - (5 * idade) + 5
        
        else:
            tmb = (10 * peso) + (6.25 * altura_cm) - (5 * idade) - 161
 
        return {
            "tmb_kcal": cls._arredondar(tmb),
            "equacao": "Mifflin-St Jeor",   
        }
    
    @classmethod
    def calcular_get(cls, tmb, nivel_atividade):
        """Estima o Gasto Energético Total. O nível de atividade deve ser: sedentario, leve, moderado, alto ou muito_alto."""
        tmb = cls._numero(tmb, "TMB")
 
        if tmb <= 0:
            raise ValueError("TMB deve ser maior que zero.")
 
        if not isinstance(nivel_atividade, str):    
            raise ValueError("Nível de atividade inválido.")
 
        nivel = nivel_atividade.strip().lower()
 
        if nivel not in cls.FATORES_ATIVIDADE:
            raise ValueError("Nível de atividade não reconhecido.")
 
        fator = cls.FATORES_ATIVIDADE[nivel]
        get = tmb * fator
 
        return {
            "get_kcal": cls._arredondar(get),
            "fator_atividade": fator,
            "nivel_atividade": nivel,
        }

 
    @classmethod
    def calcular_metabolismo(cls, peso, altura, idade, sexo, nivel_atividade):
        """Calcula IMC, TMB e GET em uma única operação."""
        imc = cls.calcular_imc(peso, altura)
        tmb = cls.calcular_tmb(peso, altura, idade, sexo)
        get = cls.calcular_get(tmb["tmb_kcal"], nivel_atividade)
 
        return {
            "imc": imc["imc"],
            "classificacao_imc": imc["classificacao"],
            "tmb_kcal": tmb["tmb_kcal"],
            "equacao_tmb": tmb["equacao"],
            "get_kcal": get["get_kcal"],
            "fator_atividade": get["fator_atividade"],
            "nivel_atividade": get["nivel_atividade"],
        }


    @classmethod
    def calcular_macronutrientes(cls, calorias, percentual_carboidratos, percentual_proteinas, percentual_gorduras,):
        """
        Calcula os gramas estimados de cada macronutriente.
        A soma dos percentuais deve ser exatamente 100%.
        Fatores energéticos: Carboidratos 4 kcal/g, Proteínas 4 kcal/g, Gorduras 9 kcal/g.
        """
        calorias = cls._numero(calorias, "Calorias")
        carboidratos = cls._numero(percentual_carboidratos, "Percentual de carboidratos")
        proteinas = cls._numero(percentual_proteinas, "Percentual de proteínas")
        gorduras = cls._numero(percentual_gorduras, "Percentual de gorduras")
 
        if calorias <= 0:
            raise ValueError("Calorias devem ser maiores que zero.")
 
        percentuais = [carboidratos, proteinas, gorduras]
 
        if any(valor < 0 or valor > 100 for valor in percentuais):
            raise ValueError("Os percentuais devem estar entre 0 e 100.")
 
        if not math.isclose(sum(percentuais), 100, abs_tol=0.01):
            raise ValueError("A soma dos percentuais deve ser 100%.")
        
        gramas_carboidratos = (calorias * carboidratos / 100) / 4
        gramas_proteinas = (calorias * proteinas / 100) / 4
        gramas_gorduras = (calorias * gorduras / 100) / 9
 
        return {
            "carboidratos": {
                "percentual": carboidratos,
                "gramas": cls._arredondar(gramas_carboidratos),
            },
 
            "proteinas": {
                "percentual": proteinas,
                "gramas": cls._arredondar(gramas_proteinas),
            },
 
            "gorduras": {
                "percentual": gorduras,
                "gramas": cls._arredondar(gramas_gorduras),
            },
    
            "calorias_totais": cls._arredondar(calorias),
        }

 
    @classmethod
    def estimar_agua(cls, peso, ml_por_kg=35):
        """Estima um volume diário de água com base no peso."""
        peso = cls._validar_peso(peso)
        ml_por_kg = cls._numero(ml_por_kg, "Mililitros por quilo")

        if not 1 <= ml_por_kg <= 100:
            raise ValueError("O valor de ml por kg deve estar entre 1 e 100.")
 
        total_ml = peso * ml_por_kg
        return {
            "agua_ml": cls._arredondar(total_ml),
            "agua_litros": cls._arredondar(total_ml / 1000),
            "ml_por_kg": ml_por_kg,
        }
