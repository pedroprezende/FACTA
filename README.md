# Projeto de Integração: ChatGuru <> Facta

Este é um servidor intermediário (middleware) construído em Python com FastAPI.

Ele implementa o "Fluxo 2":
1.  Recebe um Webhook (Post para URL) do ChatGuru quando um cliente envia uma mensagem.
2.  Responde 200 OK para o ChatGuru imediatamente.
3.  Em segundo plano, processa a mensagem do cliente (ex: "Status proposta 12345").
4.  Consulta a API da Facta para obter os dados da proposta.
5.  Envia uma mensagem de resposta ao cliente via API do ChatGuru.

## 1. Instalação e Configuração

**Pré-requisitos:** Python 3.8+

**A. Crie um Ambiente Virtual (Recomendado):**

```bash
# Crie o ambiente
python -m venv venv

# Ative o ambiente
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate