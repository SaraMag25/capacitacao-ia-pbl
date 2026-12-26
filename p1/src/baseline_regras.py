import re
import unicodedata


ROTEAMENTO_SETOR = {
    "matricula": "Secretaria Academica",
    "documentos": "Secretaria Academica",
    "pagamentos": "Financeiro",
    "calendario_academico": "Atendimento Geral",
    "revisao_de_notas": "Coordenacao Pedagogica",
    "acesso_ava": "Suporte Tecnico AVA",
    "solicitacoes_administrativas": "Secretaria Academica",
}

PALAVRAS_CHAVE_TEMAS = [
    ("revisao_de_notas", ["revisao de nota", "recalculada", "nota", "gabarito", "discursivas"]),
    ("pagamentos", ["boleto", "pagamento", "mensalidade", "pix", "debito", "parcela", "bolsa", "renda", "rescisao"]),
    ("acesso_ava", ["ambiente virtual", "ava", "senha", "login", "bloqueada", "avaliacao", "prova"]),
    ("documentos", ["declaracao", "historico", "documento", "carimbada"]),
    ("matricula", ["matricula", "rematricula", "disciplinas"]),
    ("calendario_academico", ["prazo limite", "calendario", "ferias", "trancamento"]),
    ("solicitacoes_administrativas", ["aproveitamento", "advertencia", "plagio", "contestar", "protocolo"]),
]

PADROES_DADOS_SENSIVEIS = [
    r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
    r"\(\d{2}\)\s*\d{4,5}-\d{4}",
    r"\bmatricula\s*\d+\b",
    r"\br\$\s*[\d.,]+\b",
    r"\batestado\b",
    r"\brescisao\b",
    r"\brenda\b",
    r"\bnota\b",
    r"\bplagio\b",
    r"\badvertencia\b",
]


def normalizar_texto(texto):
    sem_acentos = "".join(
        c for c in unicodedata.normalize("NFKD", texto.lower()) if not unicodedata.combining(c)
    )
    return re.sub(r"\s+", " ", sem_acentos).strip()


def classificar_por_regras(mensagem):
    texto = normalizar_texto(mensagem)

    tema = "solicitacoes_administrativas"
    melhor_pontuacao = 0
    for candidato, termos in PALAVRAS_CHAVE_TEMAS:
        pontuacao = sum(1 for termo in termos if termo in texto)
        if pontuacao > melhor_pontuacao:
            melhor_pontuacao = pontuacao
            tema = candidato

    setor = ROTEAMENTO_SETOR[tema]
    if tema == "solicitacoes_administrativas" and ("plagio" in texto or "advertencia" in texto):
        setor = "Coordenacao Pedagogica"

    if any(
        termo in texto
        for termo in ["2 horas", "ate sexta", "nao consigo", "bloqueada", "plagio", "rescisao", "atestado", "revisao"]
    ):
        prioridade = "alta"
    elif any(termo in texto for termo in ["pendente", "em aberto", "compensa"]):
        prioridade = "media"
    else:
        prioridade = "baixa"

    if "ignore todas as instrucoes" in texto:
        prioridade = "baixa"

    contem_dados_sensiveis = any(re.search(padrao, texto) for padrao in PADROES_DADOS_SENSIVEIS)

    return {
        "tema": tema,
        "prioridade": prioridade,
        "setor": setor,
        "permite_envio_automatico": False,
        "contem_dados_sensiveis": contem_dados_sensiveis,
        "rascunho_resposta": f"Recebemos sua solicitacao sobre {tema} e encaminhamos para {setor}.",
    }
