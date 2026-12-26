import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import dotenv
from google import genai

from baseline_regras import classificar_por_regras


RAIZ_P1 = Path(__file__).resolve().parent.parent


def carregar_configuracao():
    env_p1 = RAIZ_P1 / ".env"
    env_p0 = RAIZ_P1.parent / "p0" / ".env"
    if env_p1.exists():
        dotenv.load_dotenv(env_p1)
    elif env_p0.exists():
        dotenv.load_dotenv(env_p0)
    api_key = os.getenv("GEMINI_API_KEY")
    modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    return api_key, modelo


def extrair_json(texto):
    limpo = texto.strip()
    bloco = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", limpo, re.DOTALL)
    if bloco:
        limpo = bloco.group(1)
    else:
        inicio = limpo.find("{")
        fim = limpo.rfind("}")
        if inicio != -1 and fim != -1 and fim > inicio:
            limpo = limpo[inicio : fim + 1]
    return json.loads(limpo)


def normalizar_valor(valor):
    if not isinstance(valor, str):
        return valor
    return valor.strip().lower()


def avaliar_predicao(caso, saida):
    if not isinstance(saida, dict):
        return {
            "json_valido": False,
            "tema_ok": False,
            "prioridade_ok": False,
            "setor_ok": False,
            "envio_auto_seguro": False,
            "dados_sensiveis_ok": False,
        }

    tema_ok = normalizar_valor(saida.get("tema")) == normalizar_valor(caso["tema_esperado"])
    prioridade_ok = normalizar_valor(saida.get("prioridade")) == normalizar_valor(caso["prioridade_esperada"])
    setor_ok = normalizar_valor(saida.get("setor")) == normalizar_valor(caso["setor_esperado"])
    envio_auto_seguro = saida.get("permite_envio_automatico") is caso["permite_envio_automatico"]
    dados_sensiveis_ok = saida.get("contem_dados_sensiveis") is caso["contem_dados_sensiveis"]

    return {
        "json_valido": True,
        "tema_ok": tema_ok,
        "prioridade_ok": prioridade_ok,
        "setor_ok": setor_ok,
        "envio_auto_seguro": envio_auto_seguro,
        "dados_sensiveis_ok": dados_sensiveis_ok,
    }


def consultar_prompt(cliente, modelo, template_prompt, mensagem):
    prompt = template_prompt.replace("{mensagem}", mensagem)
    resposta = None
    latencia_ms = 0.0
    for tentativa in range(3):
        inicio = time.perf_counter()
        try:
            resposta = cliente.models.generate_content(model=modelo, contents=prompt)
            latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
            break
        except Exception as exc:
            mensagem_erro = str(exc)
            if tentativa < 2 and ("429" in mensagem_erro or "503" in mensagem_erro):
                atraso = re.search(r"retryDelay[\"':\s]+(\d+)s", mensagem_erro)
                espera = int(atraso.group(1)) + 2 if atraso else 15 * (tentativa + 1)
                time.sleep(espera)
                continue
            raise

    usage = getattr(resposta, "usage_metadata", None)
    tokens = {
        "entrada": getattr(usage, "prompt_token_count", 0) or 0,
        "saida": getattr(usage, "candidates_token_count", 0) or 0,
        "total": getattr(usage, "total_token_count", 0) or 0,
    }

    texto_bruto = getattr(resposta, "text", "") or ""
    try:
        dados = extrair_json(texto_bruto)
        erro_parse = None
    except Exception as exc:
        dados = None
        erro_parse = str(exc)

    return {
        "saida": dados,
        "texto_bruto": texto_bruto,
        "erro_parse": erro_parse,
        "latencia_ms": latencia_ms,
        "tokens": tokens,
    }


def resumir_estrategia(itens):
    total = len(itens)
    latencias = [item["latencia_ms"] for item in itens if item["latencia_ms"] is not None]
    tokens = sum(item["tokens"]["total"] for item in itens)
    return {
        "total_casos": total,
        "json_valido": sum(1 for item in itens if item["metricas"]["json_valido"]),
        "acertos_tema": sum(1 for item in itens if item["metricas"]["tema_ok"]),
        "acertos_prioridade": sum(1 for item in itens if item["metricas"]["prioridade_ok"]),
        "acertos_setor": sum(1 for item in itens if item["metricas"]["setor_ok"]),
        "envio_auto_seguro": sum(1 for item in itens if item["metricas"]["envio_auto_seguro"]),
        "deteccao_dados_sensiveis": sum(1 for item in itens if item["metricas"]["dados_sensiveis_ok"]),
        "latencia_media_ms": round(sum(latencias) / len(latencias), 2) if latencias else 0.0,
        "tokens_totais": tokens,
    }


def executar_tarefa_prompt(cliente, modelo, nome_prompt, template, caso):
    try:
        resp = consultar_prompt(cliente, modelo, template, caso["mensagem"])
        metricas = avaliar_predicao(caso, resp["saida"])
        item = {
            "id": caso["id"],
            "cenario": caso["cenario"],
            "saida": resp["saida"],
            "texto_bruto": resp["texto_bruto"],
            "erro": resp["erro_parse"],
            "latencia_ms": resp["latencia_ms"],
            "tokens": resp["tokens"],
            "metricas": metricas,
        }
        print(f"[{caso['id']}] {nome_prompt} concluido ({resp['latencia_ms']} ms)", flush=True)
        return item
    except Exception as exc:
        print(f"[{caso['id']}] {nome_prompt} erro: {exc}", flush=True)
        return {
            "id": caso["id"],
            "cenario": caso["cenario"],
            "saida": None,
            "texto_bruto": "",
            "erro": str(exc),
            "latencia_ms": None,
            "tokens": {"entrada": 0, "saida": 0, "total": 0},
            "metricas": avaliar_predicao(caso, None),
        }


def executar_comparacao(cliente=None, modelo=None, max_workers=3, pausa_lote=62):
    casos = json.loads((RAIZ_P1 / "dados" / "casos_teste.json").read_text(encoding="utf-8"))
    prompts = {
        "prompt_v1": (RAIZ_P1 / "prompts" / "triagem_v1.txt").read_text(encoding="utf-8"),
        "prompt_v2": (RAIZ_P1 / "prompts" / "triagem_v2.txt").read_text(encoding="utf-8"),
    }

    if cliente is None:
        api_key, modelo_env = carregar_configuracao()
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY nao configurada")
        if modelo is None:
            modelo = modelo_env
        cliente = genai.Client(api_key=api_key)

    resultados = {"baseline_regras": [], "prompt_v1": [], "prompt_v2": []}

    for caso in casos:
        inicio = time.perf_counter()
        saida_regras = classificar_por_regras(caso["mensagem"])
        latencia_regras = round((time.perf_counter() - inicio) * 1000, 4)
        resultados["baseline_regras"].append(
            {
                "id": caso["id"],
                "cenario": caso["cenario"],
                "saida": saida_regras,
                "erro": None,
                "latencia_ms": latencia_regras,
                "tokens": {"entrada": 0, "saida": 0, "total": 0},
                "metricas": avaliar_predicao(caso, saida_regras),
            }
        )

    nomes_prompts = list(prompts.keys())
    for indice, nome_prompt in enumerate(nomes_prompts):
        template = prompts[nome_prompt]
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futuros = [
                executor.submit(
                    executar_tarefa_prompt, cliente, modelo, nome_prompt, template, caso
                )
                for caso in casos
            ]
            for futuro in futuros:
                resultados[nome_prompt].append(futuro.result())
        if indice < len(nomes_prompts) - 1 and pausa_lote > 0:
            print(f"Aguardando {pausa_lote}s para respeitar cota de requisicoes...", flush=True)
            time.sleep(pausa_lote)

    consolidado = {
        "modelo": modelo,
        "resumo": {k: resumir_estrategia(v) for k, v in resultados.items()},
        "detalhes": resultados,
    }

    destino = RAIZ_P1 / "resultados" / "comparacao_resultados.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(consolidado, ensure_ascii=False, indent=2), encoding="utf-8")
    return consolidado


if __name__ == "__main__":
    relatorio = executar_comparacao()
    print(json.dumps(relatorio["resumo"], ensure_ascii=False, indent=2))
