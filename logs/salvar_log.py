from datetime import datetime
import os

class SalvarMensagemLog:
    def __init__(self, mensagem: str, log_dir: str = "log"):
        # Pega a pasta onde está este arquivo .py
        base_dir = os.path.dirname(os.path.abspath(__file__))
        caminho_log = os.path.join(base_dir, log_dir)
        
        os.makedirs(caminho_log, exist_ok=True)
        
        agora = datetime.now()
        nome_arquivo = agora.strftime("%Y-%m-%d") + ".txt"
        caminho = os.path.join(caminho_log, nome_arquivo)
        
        linha = f"[{agora.strftime('%d/%m/%Y %H:%M:%S')}] {mensagem}\n"
        
        with open(caminho, "a", encoding="utf-8") as f:
            f.write(linha)