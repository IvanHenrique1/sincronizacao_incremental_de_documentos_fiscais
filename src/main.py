import time
from . import web_automation
from . import data_processor

def executar_ciclo_bot():
    """
    Executa um ciclo completo do bot:
    1. Baixa o relatório via automação web.
    2. Processa o arquivo baixado e o insere no banco de dados.
    """
    try:
        print("\n--- 🏁 Iniciando novo ciclo do bot ---")
        web_automation.baixar_relatorio()
        data_processor.processar_ultimo_download()
        print("--- ✅ Ciclo concluído com sucesso! ---")
    except Exception as e:
        print(f"❌ Ocorreu um erro inesperado no ciclo principal: {e}")

if __name__ == "__main__":
    executar_ciclo_bot()
    # Para executar em loop, você pode usar:
    # while True:
    #     executar_ciclo_bot()
    #     print("\n🕒 Aguardando 1 hora para o próximo ciclo...")
    #     time.sleep(3600)