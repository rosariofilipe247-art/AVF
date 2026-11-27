from datetime import timedelta
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class Config:

    APP_NAME = "Avaliação nutricional"
    APP_VERSION = "1.0.0"

    SECRET_KEY = os.getenv("SECRET_KEY", )
    BANCO = BASE_DIR / os.getenv("DB_ARQUIVO", "nutri1.0.0.db")

    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    UPLOAD_DIR = BASE_DIR / "uploads"
    MAX_UPLOAD_SIZE = 10 * 1024 * 1024  

    SESION_EXPIRE_MINUTES = 30
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=SESION_EXPIRE_MINUTES)

    @classmethod
    def init_app(cls):
        if len(cls.SECRET_KEY) < 32:
            raise ValueError(
                "A chave secreta deve ter pelo menos 32 caracteres para segurança."
            )

        os.environ["FLET_SECRET_KEY"] = cls.SECRET_KEY

        cls.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

BANCO = Config.BANCO

config = Config()


