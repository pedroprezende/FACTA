import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para o ambiente
load_dotenv()

# --- Configuração do ChatGuru ---
GURUCHAT_CONFIG = {
    "api_url": os.getenv("GURUCHAT_API_URL"),
    "key": os.getenv("GURUCHAT_KEY"),
    "account_id": os.getenv("GURUCHAT_ACCOUNT_ID"),
    "phone_id": os.getenv("GURUCHAT_PHONE_ID"),
}

# --- Configuração da Facta ---
FACTA_CONFIG = {
    # ATENÇÃO: Ajuste o endpoint para a API correta (ex: /consultaPropostas)
    "api_url": os.getenv("FACTA_API_URL"),
    "api_key": os.getenv("FACTA_API_KEY"),
}

# --- Validação ---
# Verifica se todas as chaves obrigatórias foram definidas
if not all(GURUCHAT_CONFIG.values()):
    raise ValueError("Erro: Variáveis de ambiente do ChatGuru não definidas no .env")

if not all(FACTA_CONFIG.values()):
    raise ValueError("Erro: Variáveis de ambiente da Facta não definidas no .env")