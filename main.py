"""
Robô simples para fazer requisições web e salvar dados em planilha
"""
import requests
import pandas as pd
from loguru import logger
from datetime import datetime

# Configuração do loguru
logger.add(
    "logs/bot_{time:YYYY-MM-DD}.log",
    rotation="1 day",
    retention="7 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)


def fazer_requisicao_api():
    """Faz requisição para API pública de usuários"""
    url = "https://jsonplaceholder.typicode.com/users"
    
    logger.info(f"Iniciando requisição para: {url}")
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        dados = response.json()
        logger.success(f"Requisição bem sucedida! {len(dados)} usuários encontrados")
        return dados
    
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro na requisição: {e}")
        return None


def processar_dados(dados):
    """Processa os dados da API e retorna um DataFrame"""
    logger.info("Processando dados recebidos...")
    
    usuarios_processados = []
    
    for usuario in dados:
        usuarios_processados.append({
            "ID": usuario.get("id"),
            "Nome": usuario.get("name"),
            "Username": usuario.get("username"),
            "Email": usuario.get("email"),
            "Cidade": usuario.get("address", {}).get("city"),
            "Empresa": usuario.get("company", {}).get("name"),
            "Website": usuario.get("website"),
            "Telefone": usuario.get("phone")
        })
    
    df = pd.DataFrame(usuarios_processados)
    logger.info(f"DataFrame criado com {len(df)} registros")
    
    return df


def salvar_planilha(df, nome_arquivo="dados_usuarios.xlsx"):
    """Salva o DataFrame em uma planilha Excel"""
    logger.info(f"Salvando dados na planilha: {nome_arquivo}")
    
    try:
        # Adiciona timestamp na planilha
        df["Data_Extracao"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        df.to_excel(nome_arquivo, index=False, sheet_name="Usuarios")
        logger.success(f"Planilha '{nome_arquivo}' salva com sucesso!")
        return True
    
    except Exception as e:
        logger.error(f"Erro ao salvar planilha: {e}")
        return False


def main():
    """Função principal do robô"""
    logger.info("=" * 50)
    logger.info("Iniciando o Bot de Coleta de Dados")
    logger.info("=" * 50)
    
    # 1. Fazer requisição
    dados = fazer_requisicao_api()
    
    if dados is None:
        logger.error("Falha ao obter dados. Encerrando...")
        return
    
    # 2. Processar dados
    df = processar_dados(dados)
    
    # 3. Salvar planilha
    sucesso = salvar_planilha(df)
    
    if sucesso:
        logger.info("Bot finalizado com sucesso!")
    else:
        logger.warning("Bot finalizado com erros")
    
    logger.info("=" * 50)


if __name__ == "__main__":
    main()

