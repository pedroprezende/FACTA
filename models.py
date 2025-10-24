from pydantic import BaseModel
from typing import Optional

# Baseado na documentação do ChatGuru (Post para URL)
# Adicione mais campos aqui se precisar (ex: tags, campos_personalizados)
class ChatGuruWebhook(BaseModel):
    celular: str
    texto_mensagem: str
    nome: Optional[str] = None
    chat_id: Optional[str] = None