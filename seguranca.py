import hashlib
import hmac
import re 
import secrets
from werkzeug.security import check_password_hash, generate_password_hash

class Seguranca:
    
    TAMANHO_MINIMO_SENHA = 8
    TAMANHO_MAXIMO_SENHA = 1024
    NBYTES_MINIMO = 16
    NBYTES_MAXIMO = 128
    PREFIXOS_SUPORTADOS = ("pbkdf2:", "scrypt:")

    @classmethod
    def validar_forca_senha(cls, senha: str) -> str:
    
        if not isinstance(senha, str):
            raise ValueError("A senha precisa ser um texto.")

        if len(senha) < cls.TAMANHO_MINIMO_SENHA:
            raise ValueError(f"A senha deve ter pelo menos {cls.TAMANHO_MINIMO_SENHA} caracteres.")

        if len(senha) > cls.TAMANHO_MAXIMO_SENHA:
            raise ValueError("A senha não pode conter apenas espaços.")

        if not senha.strip():
            raise ValueError("A senha não pode conter apenas espaços.")

        return senha

    @classmethod
    def gerar_hash_senha(cls, senha: str) -> str:
      
        senha = cls.validar_forca_senha(senha)
        return generate_password_hash(senha, method="pbkdf2:sha256", salt_length=16)
 
 
    @staticmethod
    def verificar_senha(senha_hash: str, senha_plana: str) -> bool:
       
        if not isinstance(senha_hash, str) or not isinstance(senha_plana, str):
            return False
 
        if not senha_hash.strip() or not senha_plana:
            return False
    
        if not senha_hash.startswith(Seguranca.PREFIXOS_SUPORTADOS):
            return False
 
        try:
            return check_password_hash(senha_hash, senha_plana)

        except (ValueError, TypeError):
            return False


    @staticmethod
    def precisa_atualizar_hash(senha_hash: str) -> bool:
        
        if not isinstance(senha_hash, str) or not senha_hash.strip():
            return False
 
        return senha_hash.startswith("scrypt:")

    @classmethod
    def gerar_token_seguro(cls, nbytes: int = 32) -> tuple[str, str]:
        
        if isinstance(nbytes, bool) or not isinstance(nbytes, int):
            raise ValueError("O parâmetro nbytes deve ser um número imteiro.")

        if nbytes < cls.NBYTES_MINIMO or nbytes > cls.NBYTES_MAXIMO:
            raise ValueError(
                f"O parâmetro nbytes deve estar entre"
                f"{cls.NBYTES_MINIMO} e {cls.NBYTES_MAXIMO}"             
            )

        token_puro = secrets.token_urlsafe(nbytes)
        token_hash = cls.hash_token(token_puro)
        return token_puro, token_hash

    @staticmethod
    def hash_token(token_puro: str) -> str:
        """Gera o SHA-256 haxadecimal de um teken para busca/armazenamento seguro no banco de dados sem expor o token original."""

        if not isinstance(token_puro, str) or not token_puro.strip():
            raise ValueError("Token inválido.")

        return hashlib.sha256(token_puro.strip().encode("utf-8")).hexdigest()


    @staticmethod
    def comparar_seguro(valor_a: str, valor_b: str) -> bool:
        """Comparação em tempo constante contra ataques de timing."""

        if not isinstance(valor_a, str) or not isinstance(valor_b, str):
            return False

        return hmac.compare_digest(valor_a, valor_b)

    @staticmethod
    def normalizar_email(email: str) -> str:
        if not isinstance(email, str):
            raise ValueError("O e-mail precisa ser um texto.")

        email_limpo = email.strip().lower()

        if not email_limpo or len(email_limpo) > 254:
            raise ValueError("E-mail inválido.")

        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email_limpo):
            raise ValueError("Fornato de e-mail inválido.")

        return email_limpo

        if __name__ == "__main__":
            from models.usuario import Usuarios