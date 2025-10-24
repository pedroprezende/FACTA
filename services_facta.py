import requests
from config import FACTA_CONFIG, GURUCHAT_CONFIG
from typing import Dict, Any

# --- ETAPA 1: AUTENTICAÇÃO ---

def obter_token_facta() -> str | None:
    """
    Etapa 1: Gera um Token de autenticação na API Facta.
    O token expira em 1 hora.
    [cite: 12, 13]
    """
    # IMPORTANTE: A autenticação é Basic Auth (user:pass em Base64)
    # Você deve gerar o 'seu_hash_base64' fora daqui, 
    # ou construir a lógica de encode (base64.b64encode) aqui.
    # Vamos assumir que a 'FACTA_API_KEY' no .env é o HASH "Basic ..."
    
    url = f"{FACTA_CONFIG['api_url']}/gera-token" [cite: 15, 16] # Usando URL de Produção/Homol
    
    # ATENÇÃO: O documento pede 'Authorization: Basic {hash_base64}' [cite: 18]
    # Se sua KEY no .env não for o hash completo, ajuste esta linha
    headers = {
        "Authorization": FACTA_CONFIG['api_key'] 
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if data.get("erro") == False and data.get("token"):
            print("[Facta] Token obtido com sucesso.")
            return data["token"]
        else:
            print(f"[Facta] Erro ao obter token: {data.get('mensagem')}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Exceção ao obter token: {e}")
        return None

# --- ETAPA 2: CONSULTA DE OFERTAS (Opcional) ---

def consultar_ofertas_facta(token: str, cpf: str) -> Dict[str, Any]:
    """
    Etapa 2: Consulta ofertas disponíveis para um CPF. 
    """
    url = f"{FACTA_CONFIG['api_url']}/consignado-trabalhador/consulta-ofertas" [cite: 51]
    headers = {"Authorization": f"Bearer {token}"} [cite: 53]
    params = {"cpf": cpf} [cite: 55]
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro ao consultar ofertas: {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 3: VALIDA POLÍTICA DE CRÉDITO (Opcional) ---

def validar_politica_credito_facta(token: str, dados_validacao: dict) -> Dict[str, Any]:
    """
    Etapa 3: Consulta a política de crédito (valor/prazo máximo). [cite: 132, 133]
    'dados_validacao' deve ser um dict com:
    CPF, tempo_meses_empresa, data_nascimento, Prazo, Valor, Cnae, Sexo
    [cite: 139]
    """
    url = f"{FACTA_CONFIG['api_url']}/consignado-trabalhador/valida-politica-credito" [cite: 135]
    headers = {"Authorization": f"Bearer {token}"} [cite: 137]
    params = dados_validacao # Passa o dict como query params
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro ao validar política: {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 4: CONSULTA OPERAÇÕES DISPONÍVEIS ---

def consultar_operacoes_disponiveis_facta(token: str, dados_consulta: dict) -> Dict[str, Any]:
    """
    Etapa 4: Consulta valores e tabelas (simulador). [cite: 180]
    'dados_consulta' deve ser um dict com:
    produto, tipo_operacao, averbador, convenio, opcao_valor,
    cpf, data_nascimento, valor_renda, (e opcionais prazo, valor_parcela)
    [cite: 186, 192]
    """
    url = f"{FACTA_CONFIG['api_url']}/proposta/operacoes-disponiveis" [cite: 182]
    headers = {"Authorization": f"Bearer {token}"} [cite: 184]
    params = dados_consulta
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro ao consultar operações: {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 5: SIMULADOR (ETAPA 1 CADASTRO) ---

def criar_simulacao_etapa1_facta(token: str, dados_simulacao: dict) -> Dict[str, Any]:
    """
    Etapa 5: Define os valores da operação (Etapa 1 do simulador). [cite: 268]
    Envia como 'form-data'. [cite: 274]
    """
    url = f"{FACTA_CONFIG['api_url']}/proposta/etapa1-simulador" [cite: 270, 271]
    headers = {"Authorization": f"Bearer {token}"} [cite: 273]
    # 'dados_simulacao' deve conter os campos obrigatórios [cite: 275, 281]
    
    try:
        response = requests.post(url, headers=headers, data=dados_simulacao)
        response.raise_for_status()
        return response.json() # Espera um { "id_simulador": "..." } 
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro na Etapa 1 (Simulador): {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 6: DADOS PESSOAIS (ETAPA 2 CADASTRO) ---

def enviar_dados_pessoais_etapa2_facta(token: str, dados_pessoais: dict) -> Dict[str, Any]:
    """
    Etapa 6: Envia os dados pessoais do cliente. [cite: 335]
    Envia como 'form-data'. [cite: 341]
    'dados_pessoais' deve conter TODOS os campos obrigatórios [cite: 342, 349]
    """
    url = f"{FACTA_CONFIG['api_url']}/proposta/etapa2-dados-pessoais" [cite: 337, 338]
    headers = {"Authorization": f"Bearer {token}"} [cite: 340]
    
    try:
        response = requests.post(url, headers=headers, data=dados_pessoais)
        response.raise_for_status()
        return response.json() # Espera um { "codigo_cliente": "..." } 
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro na Etapa 2 (Dados Pessoais): {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 7: PROPOSTA CADASTRO (ETAPA 3 CADASTRO) ---

def criar_proposta_etapa3_facta(token: str, id_simulador: str, codigo_cliente: str) -> Dict[str, Any]:
    """
    Etapa 7: Vincula simulação e cliente, gerando a proposta. [cite: 440]
    Retorna a URL de formalização. [cite: 441, 485]
    """
    url = f"{FACTA_CONFIG['api_url']}/proposta/etapa3-proposta-cadastro" [cite: 443, 444]
    headers = {"Authorization": f"Bearer {token}"} [cite: 446]
    payload = {
        "id_simulador": id_simulador, [cite: 448]
        "codigo_cliente": codigo_cliente [cite: 448]
        # "tipo_formalizacao": "DIG" (Opcional) [cite: 448]
    }
    
    try:
        response = requests.post(url, headers=headers, data=payload)
        response.raise_for_status()
        # Espera { "codigo": "...", "url_formalizacao": "..." } [cite: 484, 485]
        return response.json() 
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro na Etapa 3 (Cadastro Proposta): {e}")
        return {"erro": True, "mensagem": str(e)}

# --- ETAPA 8: ENVIO DO LINK (Opcional) ---

def enviar_link_formalizacao_facta(token: str, codigo_af: str, tipo_envio: str) -> Dict[str, Any]:
    """
    Etapa 8: Solicita à Facta o envio do link por SMS ou WhatsApp. 
    'tipo_envio' deve ser "Whatsapp" ou "sms". [cite: 504]
    'codigo_af' é o 'codigo' retornado na Etapa 7. [cite: 504]
    """
    url = f"{FACTA_CONFIG['api_url']}/proposta/envio-link" [cite: 490, 491]
    headers = {"Authorization": f"Bearer {token}"} [cite: 502]
    payload = {
        "codigo_af": codigo_af, [cite: 504]
        "tipo_envio": tipo_envio [cite: 504]
    }
    
    try:
        response = requests.post(url, headers=headers, data=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[Facta] Erro ao Enviar Link: {e}")
        return {"erro": True, "mensagem": str(e)}