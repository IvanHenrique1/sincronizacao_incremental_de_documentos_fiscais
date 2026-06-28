import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# --- Credenciais Web ---
ARQUIVEI_EMAIL = os.getenv("ARQUIVEI_EMAIL")
ARQUIVEI_SENHA = os.getenv("ARQUIVEI_SENHA")

# --- Configurações do Banco de Dados ---
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

# --- Caminhos ---
# Define o caminho de downloads do usuário de forma dinâmica
DOWNLOADS_PATH = os.path.join(os.path.expanduser("~"), "Downloads")

print("✅ Configurações carregadas.")
