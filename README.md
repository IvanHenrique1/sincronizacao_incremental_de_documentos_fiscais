# Bot Qive - Pipeline de Sincronização de Documentos Fiscais

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-blue?style=for-the-badge&logo=postgresql)
![Selenium](https://img.shields.io/badge/Selenium-4-green?style=for-the-badge&logo=selenium)

Projeto baseado em um problema real de integração de documentos fiscais, adaptado para demonstração com dados e credenciais anonimizados.

Este projeto consiste em um pipeline de dados desenvolvido em Python para automatizar a extração, tratamento e armazenamento de notas fiscais a partir de uma plataforma web (Arquivei), com o objetivo de alimentar um dashboard em Power BI de forma quase instantânea.

## O Problema

A consulta de notas fiscais era um processo manual, realizado por múltiplos operadores que acessavam uma plataforma centralizadora para extrair repetidamente os mesmos relatórios ao longo do dia. Essa abordagem gerava diversos gargalos:

*   **Retrabalho:** A mesma tarefa era executada várias vezes por diferentes pessoas.
*   **Latência da Informação:** Os dados demoravam para serem consolidados e disponibilizados para análise.
*   **Custo:** A integração oficial via API, que resolveria o problema, possuía um custo que inviabilizava sua implementação na empresa.

## A Solução

Para resolver esses desafios, foi desenvolvido um pipeline de sincronização incremental em Python. A solução automatiza todo o fluxo, desde a extração dos dados até sua disponibilização para consumo.

O robô (RPA) realiza uma carga incremental, validando os registros já existentes no banco de dados e inserindo apenas as novas notas fiscais. Os dados sincronizados são então disponibilizados em um dashboard no Power BI com filtros dinâmicos, oferecendo uma visão atualizada e acessível.

### Impacto Gerado

*   **Eficiência Operacional:** Eliminou completamente as consultas manuais e repetitivas.
*   **Informação em Tempo Real:** Reduziu a defasagem na disponibilização das informações para aproximadamente 2 minutos.
*   **Redução de Custos:** Dispensou a necessidade de contratar a API comercial da plataforma, gerando economia direta.

## Arquitetura e Fluxo de Execução

O projeto foi estruturado de forma modular para garantir a manutenibilidade e clareza do código. O fluxo de execução ocorre da seguinte maneira:

1.  **Orquestração (`main.py`):** O script principal inicia o ciclo de execução.
2.  **Automação Web (`web_automation.py`):**
    *   Utilizando **Selenium**, o robô abre um navegador Chrome.
    *   Realiza o login de forma segura na plataforma Arquivei, utilizando credenciais armazenadas em variáveis de ambiente.
    *   Navega pela interface, aplica filtros para buscar apenas as notas do dia corrente e solicita a exportação de um relatório em formato `.xls`.
    *   Monitora a pasta de downloads e aguarda o arquivo ser completamente baixado, retornando seu caminho.
3.  **Processamento de Dados (`data_processor.py`):**
    *   Recebe o caminho do arquivo `.xls` baixado.
    *   Utiliza a biblioteca **Pandas** para ler o relatório.
    *   Realiza um processo de ETL: limpa, normaliza (remove acentos e caracteres especiais) e preenche valores nulos.
    *   Salva os dados tratados em um novo arquivo `.csv` temporário.
4.  **Carga no Banco de Dados (`database.py`):**
    *   Conecta-se ao banco de dados **PostgreSQL**.
    *   Cria uma tabela de *staging* (temporária) com a mesma estrutura da tabela de produção.
    *   Realiza uma carga em lote (`COPY`) do arquivo `.csv` para a tabela de *staging*, o que é extremamente performático.
    *   Executa um comando `INSERT INTO ... ON CONFLICT DO NOTHING`. Essa é a chave da carga incremental: o PostgreSQL tenta inserir os registros e, caso encontre uma nota fiscal (baseado em uma chave primária composta), ele simplesmente a ignora, garantindo que não haja duplicatas.
    *   Ao final, a conexão é fechada e a tabela de *staging* é descartada.

## Tecnologias Utilizadas

*   **Linguagem:** Python 3.10+
*   **Automação Web:** Selenium
*   **Banco de Dados:** PostgreSQL
*   **Análise e Manipulação de Dados:** Pandas
*   **Conector do Banco:** Psycopg2
*   **Gerenciamento de Segredos:** Python-dotenv
*   **Visualização de Dados:** Power BI (consome os dados do PostgreSQL)

## Configuração do Ambiente

Siga os passos abaixo para configurar e executar o projeto.

### Pré-requisitos

*   Python 3.10 ou superior
*   Um servidor PostgreSQL ativo
*   Google Chrome instalado

### Instalação

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/IvanHenrique1/sincronizacao_incremental_de_documentos_fiscais.git
    cd sincronizacao_incremental_de_documentos_fiscais
    ```

2.  **Crie e ative um ambiente virtual (recomendado):**
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Linux / macOS
    source venv/bin/activate
    ```

3.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure as variáveis de ambiente:**
    *   Renomeie o arquivo `.env.example` para `.env`.
    *   Abra o arquivo `.env` e preencha com suas credenciais do Arquivei e do banco de dados PostgreSQL.
    ```env
    # Credenciais do Arquivei
    ARQUIVEI_EMAIL="seu_email@empresa.com"
    ARQUIVEI_SENHA="sua_senha"

    # Configurações do Banco de Dados
    DB_NAME="supply"
    DB_USER="postgres"
    DB_PASSWORD="sua_senha_do_banco"
    DB_HOST="localhost"
    DB_PORT="5432"
    ```

## Como Executar

Para executar o robô, utilize o seguinte comando a partir da pasta raiz do projeto:

```bash
python -m src.main
```

O robô executará um ciclo completo de extração e carga. Para agendar execuções recorrentes, você pode utilizar o Agendador de Tarefas do Windows ou o `cron` no Linux.
