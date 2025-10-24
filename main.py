from fastapi import FastAPI, BackgroundTasks, Request
from models import ChatGuruWebhook

# Importando todas as nossas funções de serviço
from services_chatguru import enviar_mensagem_guru
from services_consent import gerar_texto_consentimento_lgpd
from services_facta import (
    obter_token_facta,
    consultar_operacoes_disponiveis_facta,
    criar_simulacao_etapa1_facta,
    enviar_dados_pessoais_etapa2_facta,
    criar_proposta_etapa3_facta
    # Importe outras funções (como consultar_ofertas) se for usá-las
)
import config  # Importa para forçar a validação inicial das chaves .env

app = FastAPI(
    title="API de Integração ChatGuru-Facta",
    description="Assistente para criação de propostas 'Crédito do Trabalhador'."
)

# ==============================================================================
# "BANCO DE DADOS" EM MEMÓRIA
# ==============================================================================
# ATENÇÃO: Este dicionário armazena o estado da conversa de cada cliente.
# Se o servidor reiniciar, todos os dados são perdidos.
# Para produção, substitua isso por um banco de dados (ex: Redis, PostgreSQL).
#
# Formato:
# user_states = {
#     "558199998888": {
#         "state": "awaiting_cpf",
#         "facta_token": "ey...",
#         "dados_cliente": {}
#     }
# }
user_states = {}
# ==============================================================================


def run_facta_pipeline(chat_number: str, cpf_cliente: str):
    """
    Esta é a função de background que executa o pipeline completo da API Facta
    APÓS o cliente ter fornecido o CPF.
    """
    
    # Busca ou cria o estado do usuário
    user_data = user_states.get(chat_number, {})
    
    # ----------------------------------------------------------------------
    # ETAPA 1: OBTER TOKEN
    # ----------------------------------------------------------------------
    print(f"[Pipeline {chat_number}] Iniciando. Obtendo token...")
    token = obter_token_facta()
    if not token:
        enviar_mensagem_guru(chat_number, "Desculpe, não consegui me conectar ao sistema da Facta no momento. Tente novamente mais tarde.")
        if chat_number in user_states:
            del user_states[chat_number]
        return

    enviar_mensagem_guru(chat_number, f"Ótimo! Recebi seu CPF. Estou autenticado e vou buscar suas ofertas. Só um momento...")

    # ----------------------------------------------------------------------
    # DADOS DE EXEMPLO (IMPORTANTE)
    # ----------------------------------------------------------------------
    # No fluxo real, você pediria TODOS estes dados ao cliente via chatbot.
    # Para este demo, vamos usar dados fixos + o CPF que recebemos.
    # !! VOCÊ PRECISA AJUSTAR ESTES DADOS PARA VALORES VÁLIDOS !!
    DADOS_CLIENTE_EXEMPLO = {
        "cpf": cpf_cliente,
        "data_nascimento": "01/01/1990", # Formato dd/mm/aaaa
        "valor_renda": "3500.00",
        "nome": "Cliente Teste Python",
        "sexo": "M",
        "estado_civil": "1", # Consultar método: estado-civil
        "rg": "12345678",
        "estado_rg": "RS", # Consultar método: estado
        "orgao_emissor": "SSP", # Consultar método: orgao-emissor
        "data_expedicao": "01/01/2015",
        "estado_natural": "RS",
        "cidade_natural": "35", # Consultar método: cidade
        "nacionalidade": "1",
        "celular": chat_number.replace("55", ""), # (051)99999-9999
        "cep": "90020011",
        "endereco": "Rua dos Andradas",
        "numero": "1409",
        "bairro": "Centro",
        "cidade": "35", # Consultar método: cidade
        "estado": "RS", # Consultar método: estado
        "nome_mae": "Mae Teste Python",
        "nome_pai": "Pai Teste Python",
        "valor_patrimonio": "1", # Consultar método: valor-patrimonial
        "cliente_iletrado_impossibilitado": "N",
        "tipo_conta": "C", # C-corrente ou P-poupança
        "banco": "001",
        "agencia": "1234",
        "conta": "567890",
        "matricula": "ABC12345",
        "cnpj_empregador": "15581638000130", # CNPJ Válido
        "data_admissao": "01/01/2018", # Data Válida
        "tipo_chave_pix": "1", # 1 = CPF
        "chave_pix": cpf_cliente,
        "login_certificado": "1024_API", # Login do seu usuário/parceiro
        "vendedor": "1024_API" # Opcional
    }

    try:
        # ----------------------------------------------------------------------
        # ETAPA 4: CONSULTAR OPERAÇÕES DISPONÍVEIS
        # ----------------------------------------------------------------------
        print(f"[Pipeline {chat_number}] Etapa 4: Consultando operações...")
        params_etapa4 = {
            "produto": "D",
            "tipo_operacao": "13",
            "averbador": "10010",
            "convenio": "3",
            "opcao_valor": "2", # 1-contrato ou 2-parcela
            "valor_parcela": "300", # Valor desejado de exemplo
            "cpf": DADOS_CLIENTE_EXEMPLO["cpf"],
            "data_nascimento": DADOS_CLIENTE_EXEMPLO["data_nascimento"],
            "valor_renda": DADOS_CLIENTE_EXEMPLO["valor_renda"]
        }
        operacoes = consultar_operacoes_disponiveis_facta(token, params_etapa4)
        if operacoes.get("erro", True) or not operacoes.get("tabelas"):
            raise Exception(f"Erro Etapa 4: {operacoes.get('mensagem', 'Nenhuma tabela encontrada.')}")

        # Pega a primeira oferta disponível
        oferta_escolhida = operacoes["tabelas"][0]
        print(f"[Pipeline {chat_number}] Oferta encontrada: {oferta_escolhida['tabela']}")
        enviar_mensagem_guru(chat_number, f"Ótimo! Encontrei uma oferta para você:\n\nCrédito: R$ {oferta_escolhida['valor_liquido']}\nPrazo: {oferta_escolhida['prazo']} parcelas\nValor da Parcela: R$ {oferta_escolhida['parcela']}\n\nEstou iniciando a criação da sua proposta...")

        # ----------------------------------------------------------------------
        # ETAPA 5: CRIAR SIMULAÇÃO (ETAPA 1 CADASTRO)
        # ----------------------------------------------------------------------
        print(f"[Pipeline {chat_number}] Etapa 5: Criando simulação...")
        params_etapa5 = {
            "produto": "D",
            "tipo_operacao": "13",
            "averbador": "10010",
            "convenio": "3",
            "cpf": DADOS_CLIENTE_EXEMPLO["cpf"],
            "data_nascimento": DADOS_CLIENTE_EXEMPLO["data_nascimento"],
            "login_certificado": DADOS_CLIENTE_EXEMPLO["login_certificado"],
            "vendedor": DADOS_CLIENTE_EXEMPLO.get("vendedor"),
            "codigo_tabela": oferta_escolhida["codigoTabela"],
            "prazo": oferta_escolhida["prazo"],
            "valor_operacao": oferta_escolhida["contrato"], # 'contrato' ou 'valor_liquido'
            "valor_parcela": oferta_escolhida["parcela"],
            "coeficiente": oferta_escolhida["coeficiente"]
        }
        simulacao = criar_simulacao_etapa1_facta(token, params_etapa5)
        if simulacao.get("erro", True):
            raise Exception(f"Erro Etapa 5: {simulacao.get('mensagem', 'Falha ao criar simulação.')}")
        
        id_simulador = simulacao["id_simulador"]
        print(f"[Pipeline {chat_number}] Simulação criada: {id_simulador}")

        # ----------------------------------------------------------------------
        # ETAPA 6: ENVIAR DADOS PESSOAIS (ETAPA 2 CADASTRO)
        # ----------------------------------------------------------------------
        print(f"[Pipeline {chat_number}] Etapa 6: Enviando dados pessoais...")
        # A Etapa 6 espera TODOS os dados do cliente.
        # Adicionamos o id_simulador que acabamos de receber
        DADOS_CLIENTE_EXEMPLO["id_simulador"] = id_simulador
        
        # 'params_etapa6' são os próprios DADOS_CLIENTE_EXEMPLO
        pessoais = enviar_dados_pessoais_etapa2_facta(token, DADOS_CLIENTE_EXEMPLO)
        if pessoais.get("erro", True):
            raise Exception(f"Erro Etapa 6: {pessoais.get('mensagem', 'Falha ao enviar dados pessoais.')}")

        codigo_cliente = pessoais["codigo_cliente"]
        print(f"[Pipeline {chat_number}] Cliente cadastrado/atualizado: {codigo_cliente}")

        # ----------------------------------------------------------------------
        # ETAPA 7: CRIAR PROPOSTA (ETAPA 3 CADASTRO)
        # ----------------------------------------------------------------------
        print(f"[Pipeline {chat_number}] Etapa 7: Criando proposta...")
        proposta = criar_proposta_etapa3_facta(token, id_simulador, codigo_cliente)
        if proposta.get("erro", True) or not proposta.get("url_formalizacao"):
            raise Exception(f"Erro Etapa 7: {proposta.get('mensagem', 'Falha ao gerar proposta.')}")

        url_formalizacao = proposta["url_formalizacao"]
        print(f"[Pipeline {chat_number}] Proposta criada com sucesso!")

        # ----------------------------------------------------------------------
        # SUCESSO! Envia o link para o cliente
        # ----------------------------------------------------------------------
        mensagem_sucesso = (
            f"Sua proposta foi criada com sucesso!\n\n"
            f"Agora, falta apenas a sua assinatura digital (formalização) para concluir.\n\n"
            f"Acesse o link seguro abaixo para revisar e assinar seu contrato:\n"
            f"{url_formalizacao}"
        )
        enviar_mensagem_guru(chat_number, mensagem_sucesso)

    except Exception as e:
        # ----------------------------------------------------------------------
        # TRATAMENTO DE ERRO (qualquer falha no pipeline)
        # ----------------------------------------------------------------------
        print(f"[Pipeline {chat_number}] ERRO: {e}")
        enviar_mensagem_guru(chat_number, f"Desculpe, ocorreu um erro ao processar sua solicitação: {e}. Por favor, tente novamente mais tarde.")
    
    finally:
        # ----------------------------------------------------------------------
        # LIMPEZA: Remove o estado do usuário, finalizando a conversa
        # ----------------------------------------------------------------------
        if chat_number in user_states:
            del user_states[chat_number]
            print(f"[Pipeline {chat_number}] Estado limpo. Conversa finalizada.")


# ==============================================================================
# O ENDPOINT PRINCIPAL (ROTEADOR DE CONVERSA)
# ==============================================================================

@app.post("/webhook-guru")
async def handle_guru_webhook(webhook_data: ChatGuruWebhook, background_tasks: BackgroundTasks):
    """
    Este é o endpoint principal que o ChatGuru vai chamar.
    Ele funciona como um "roteador" que decide o que fazer
    com base no estado atual da conversa do cliente.
    """
    
    chat_number = webhook_data.celular
    text = webhook_data.texto_mensagem.lower().strip()
    
    # Busca o estado atual do usuário. Se não existir, o estado é "start"
    user_state_info = user_states.get(chat_number, {"state": "start"})
    current_state = user_state_info["state"]

    print(f"[Roteador] Webhook de {chat_number}. Estado: {current_state}. Msg: '{text}'")
    
    # --- Rota 1: Início da Conversa ---
    if current_state == "start":
        if text == "crédito" or text == "simular" or text == "facta":
            # 1. Envia o Termo de Consentimento LGPD
            consent_text = gerar_texto_consentimento_lgpd()
            enviar_mensagem_guru(chat_number, consent_text)
            
            # 2. Atualiza o estado do usuário para "aguardando consentimento"
            user_states[chat_number] = {"state": "awaiting_consent", "dados_cliente": {}}
        else:
            enviar_mensagem_guru(chat_number, "Olá! Digite 'crédito' para iniciar uma simulação.")

    # --- Rota 2: Aguardando Resposta do Consentimento ---
    elif current_state == "awaiting_consent":
        if text == "sim":
            # 1. Envia pedido de CPF
            enviar_mensagem_guru(chat_number, "Excelente! Para começar, por favor, digite seu CPF (apenas números).")
            
            # 2. Atualiza o estado
            user_states[chat_number]["state"] = "awaiting_cpf"
            
        elif text == "não":
            # 1. Envia mensagem de cancelamento
            enviar_mensagem_guru(chat_number, "Entendido. Sem sua autorização, não posso prosseguir. Fico à disposição se mudar de ideia.")
            
            # 2. Limpa o estado
            del user_states[chat_number]
        else:
            enviar_mensagem_guru(chat_number, "Por favor, responda apenas 'Sim' ou 'Não' para autorizar o uso dos seus dados.")

    # --- Rota 3: Aguardando o CPF ---
    elif current_state == "awaiting_cpf":
        # (Aqui você deve adicionar uma validação de CPF)
        cpf_recebido = re.sub(r'[^0-9]', '', text) # Limpa pontos e traços
        
        if len(cpf_recebido) == 11:
            # 1. Confirma recebimento e inicia o pipeline em background
            enviar_mensagem_guru(chat_number, "Recebi seu CPF. Vou iniciar a busca pelas melhores ofertas para você. Isso pode levar um momento...")
            
            # 2. Chama o pipeline completo em segundo plano
            background_tasks.add_task(run_facta_pipeline, chat_number, cpf_recebido)
            
            # 3. Atualiza o estado para "processando"
            user_states[chat_number]["state"] = "processing"
        else:
            enviar_mensagem_guru(chat_number, "CPF inválido. Por favor, digite seu CPF contendo 11 números.")

    # --- Rota 4: Processando (evita que o cliente envie mais coisas) ---
    elif current_state == "processing":
        enviar_mensagem_guru(chat_number, "Estou processando sua solicitação anterior. Por favor, aguarde um momento.")

    # Responde 200 OK imediatamente para o ChatGuru
    return {"status": "webhook_recebido_e_processado"}


@app.get("/")
def read_root():
    """Endpoint inicial apenas para verificar se o servidor está online."""
    return {"status": "Servidor de integração Facta-ChatGuru (v2) online"}

# Para rodar:
# uvicorn main:app --host 0.0.0.0 --port 8000