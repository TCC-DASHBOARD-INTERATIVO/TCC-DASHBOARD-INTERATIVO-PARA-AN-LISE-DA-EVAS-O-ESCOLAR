import psycopg
from dotenv import load_dotenv
from logs.salvar_log import SalvarMensagemLog
import os
from pathlib import Path
from dotenv import load_dotenv
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path, encoding='latin-1')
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
            host = os.getenv('NAME_SERVER')
            port = os.getenv('DB_PORT')
            dbname = os.getenv('HOST_NAME')
            user = os.getenv('DB_USER')
            self._connection = psycopg.connect(
                host=host,
                dbname=dbname,
                port=port,
                user=user,
                password=os.getenv('DB_PASSWORD')
            )
            SalvarMensagemLog("Conexão estabelecida com sucesso!")
            
        except Exception as e:
            SalvarMensagemLog(f"ERRO CRÍTICO NA CONEXÃO: {str(e)}")
            raise e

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