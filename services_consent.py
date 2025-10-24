def gerar_texto_consentimento_lgpd() -> str:
    """
    Gera o texto de consentimento (LGPD) que o chatbot deve enviar
    ANTES de coletar dados ou chamar a API da Facta.
    
    IMPORTANTE: Este texto é um EXEMPLO. 
    Você DEVE validá-lo com seu time jurídico/compliance.
    """
    
    texto = (
        "Para darmos continuidade à sua simulação de Crédito do Trabalhador, "
        "precisamos da sua autorização para consultar e tratar seus dados pessoais "
        "(como CPF, nome, data de nascimento e dados de crédito) "
        "junto à Facta Financeira, em conformidade com a Lei Geral de "
        "Proteção de Dados (LGPD).\n\n"
        "Você autoriza esta consulta?"
        "\n\n"
        "Responda 'Sim' para autorizar ou 'Não' para cancelar."
    )
    return texto