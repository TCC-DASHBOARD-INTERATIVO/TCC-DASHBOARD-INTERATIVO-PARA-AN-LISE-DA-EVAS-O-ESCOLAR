import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from logs.salvar_log import SalvarMensagemLog


env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


class Database:
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connect()
        return cls._instance

    def _connect(self):
        try:
            database_url = os.getenv("DATABASE_URL")

            if database_url:
                self._connection = psycopg.connect(database_url)
            else:
                self._connection = psycopg.connect(
                    host=os.getenv("NAME_SERVER", "127.0.0.1"),
                    dbname=os.getenv("HOST_NAME", "TCC_EVASAO_BANCO_DE_DADOS"),
                    port=os.getenv("DB_PORT", "5432"),
                    user=os.getenv("DB_USER"),
                    password=os.getenv("DB_PASSWORD"),
                    sslmode=os.getenv("DB_SSLMODE", "prefer"),
                )

            SalvarMensagemLog("Conexão estabelecida com sucesso!")

        except Exception as e:
            SalvarMensagemLog(f"ERRO CRÍTICO NA CONEXÃO: {str(e)}")
            raise

    def get_connection(self):
        return self._connection

    def get_cursor(self):
        if self._connection:
            return self._connection.cursor()
        return None

    def close(self):
        if self._connection:
            self._connection.close()
            Database._instance = None
            SalvarMensagemLog("Conexão encerrada pelo usuário.")