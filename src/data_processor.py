import os
import glob
import pandas as pd
import unicodedata
import re
from . import config
from . import database

def limpar_texto(texto):
    """Normaliza e limpa uma string, removendo acentos e caracteres especiais."""
    if pd.isna(texto):
        return texto
    texto = unicodedata.normalize('NFKD', str(texto)).encode('ASCII', 'ignore').decode('utf-8')
    texto = re.sub(r';', '', texto)  # remove todos os ;
    texto = re.sub(r'[^A-Za-z0-9\s.,:_-]', '', texto)  # remove caracteres indesejados
    return texto

def processar_arquivo_baixado(caminho_do_arquivo):
    """
    Processa um arquivo específico com Pandas, limpa os dados
    e carrega os dados para o banco de dados.
    """
    if not os.path.exists(caminho_do_arquivo):
        print(f"❌ Arquivo não encontrado em: {caminho_do_arquivo}")
        return

    # === Tratamento com pandas ===
    ext = os.path.splitext(caminho_do_arquivo)[1].lower()
    try:
        if ext == ".xls":
            df = pd.read_excel(caminho_do_arquivo, sheet_name=1, skiprows=0)
        else:
            print(f"Extensão não suportada: {ext}")
            return
    except Exception as e:
        print(f"❌ Erro ao ler o arquivo {caminho_do_arquivo}: {e}")
        return

    # Preencher nulos (string vazia para texto, 0 para números)
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].fillna("")
        else:
            df[col] = df[col].fillna(0)

    # Aplicar limpeza em todas as células
    df = df.map(limpar_texto)

    # Monta nome do CSV de saída
    csv_path = os.path.splitext(caminho_do_arquivo)[0] + "_tratado.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8", sep=';')

    print(f"\nArquivo tratado e salvo em: {csv_path}")

    # Carrega o CSV tratado para o banco de dados
    database.carregar_csv(csv_path)