import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# --- Credenciais Web ---
WEB_USER = os.getenv("WEB_USER", "planejamento@porfolio.com.br")
WEB_PASSWORD = os.getenv("WEB_PASSWORD", "Portf0li@2030")

# --- Configurações do Banco de Dados ---
DB_NAME = os.getenv("DB_NAME", "supply")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "********")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# --- Caminhos ---
# Define o caminho de downloads do usuário de forma dinâmica
DOWNLOADS_PATH = os.path.join(os.path.expanduser("~"), "Downloads")

print("✅ Configurações carregadas.")