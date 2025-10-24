import requests
from config import GURUCHAT_CONFIG

def enviar_mensagem_guru(chat_number: str, text: str) -> bool:
    """
    Envia uma mensagem de resposta via ChatGuru (usando a API deles).
    Retorna True se sucesso, False se falhar.
    """
    
    # Payload obrigatório da API ChatGuru
    payload = {
        "key": GURUCHAT_CONFIG['key'],
        "account_id": GURUCHAT_CONFIG['account_id'],
        "phone_id": GURUCHAT_CONFIG['phone_id'],
        "chat_number": chat_number,
        "action": "message_send",
        "text": text
    }
    
    print(f"[ChatGuru] Enviando para {chat_number}: {text}")

    try:
        # A API do ChatGuru espera 'application/x-www-form-urlencoded',
        # então usamos 'data=' (e não 'json=')
        response = requests.post(GURUCHAT_CONFIG['api_url'], data=payload)
        response.raise_for_status()
        
        print(f"[ChatGuru] Mensagem enviada com sucesso.")
        return True
    
    except requests.exceptions.RequestException as e:
        print(f"[ChatGuru] Erro ao enviar mensagem: {e}")
        return False