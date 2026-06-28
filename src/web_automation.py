import time
from datetime import date
from selenium import webdriver
import os
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from . import config

def _esperar_novo_arquivo(pasta_download, timeout_segundos=90):
    """
    Monitora a pasta de downloads esperando por um novo arquivo .xls.
    Retorna o caminho do arquivo ou lança uma exceção de Timeout.
    """
    segundos = 0
    arquivos_antes = {f for f in os.listdir(pasta_download) if f.endswith('.xls')}
    
    while segundos < timeout_segundos:
        arquivos_depois = {f for f in os.listdir(pasta_download) if f.endswith('.xls')}
        novos_arquivos = arquivos_depois - arquivos_antes
        
        if novos_arquivos:
            nome_arquivo = novos_arquivos.pop()
            print(f"✅ Arquivo '{nome_arquivo}' detectado na pasta de downloads.")
            return os.path.join(pasta_download, nome_arquivo)
        
        time.sleep(1)
        segundos += 1
    raise TimeoutError("Tempo de espera para o download do arquivo excedido.")
def baixar_relatorio():
    """
    Automatiza o login em um site, navega até a seção de relatórios,
    filtra pela data atual e realiza o download de um arquivo Excel.
    """
    # Configurações do Chrome para evitar detecção e pop-ups
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)
    chrome_options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "download.default_directory": config.DOWNLOADS_PATH, # Garante o diretório de download
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
    })

    # Inicializa o driver (WebDriver-Manager não é mais necessário no Selenium 4.6+)
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 20)
    
    try:
        print("🚀 Iniciando automação web...")
        driver.get("https://auth.arquivei.com.br/auth/realms/saas/protocol/openid-connect/auth?approval_prompt=force&client_id=saas&redirect_uri=https%3A%2F%2Fapp.arquivei.com.br%2Foauth2%2Fcallback&response_type=code&scope=openid+profile+email&state=rRzNyaF0M9MSDVX0M-WxEAL_z9NjPyB77xX8dQXfFME%3A%2F")

        # Preencher usuário e senha
        wait.until(EC.presence_of_element_located((By.ID, "email"))).send_keys(config.ARQUIVEI_EMAIL)
        driver.find_element(By.ID, "password").send_keys(config.ARQUIVEI_SENHA)
        time.sleep(1)
        
        # Clicar no botão de login
        driver.find_element(By.XPATH, '//*[@id="kc-login-form"]/div[3]/div[2]/button').click()
        print("👤 Login realizado.")
        
        # Navegação pós-login
        wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="application-layout"]/div[2]/div[1]/div[2]/div/ul/div[4]/a[1]/div'))).click()  # Clica no campo Notas
        time.sleep(3)
        wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="select-detail"]'))).click()
        driver.find_element(By.XPATH, "//div[text()='Itens']").click() # Clica no campo "Itens"
        time.sleep(3)
        
        # Filtros
        driver.find_element(By.XPATH, "//label[@id='label-all-filters']").click() # Clica em todos os filtros
        time.sleep(3)
        wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="emission-period"]'))).click() # Clica mes anterior
        time.sleep(1)
        driver.find_element(By.XPATH, '//*[@id="react-select-6-input"]').send_keys(Keys.RETURN) # Clica no campo "Período Personalizado"
        time.sleep(1)
        
        # Preenchimento de datas
        data_hoje = date.today().strftime("%d/%m/%Y")
        print(f"📅 Filtrando relatórios para a data: {data_hoje}")
        
        campo_data_inicial = driver.find_element(By.CSS_SELECTOR, "#emission-date-begin input")
        campo_data_inicial.click()
        campo_data_inicial.clear()
        campo_data_inicial.send_keys(data_hoje)
        
        campo_data_final = driver.find_element(By.CSS_SELECTOR, "#emission-date-end input")
        campo_data_final.click()
        campo_data_final.clear()
        campo_data_final.send_keys(data_hoje)
        
        # Exportação
        driver.find_element(By.ID, "export-report-before-view").click() # Clica no exportar
        time.sleep(2)
        driver.find_element(By.LINK_TEXT, "Exportar Para Excel (Xls)").click() # Seleciona a opção de Export
        print("⏳ Aguardando download do relatório...")
        return _esperar_novo_arquivo(config.DOWNLOADS_PATH)

    finally:
        driver.quit()
        print("🚪 Navegador fechado.")