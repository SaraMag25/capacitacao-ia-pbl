# P1 — Análise de Viabilidade para Atendimento com IA

Análise técnica para avaliar se, onde, como e sob quais condições a inteligência artificial (LLMs) deve — ou não deve — ser utilizada no atendimento estudantil de uma instituição de ensino digital.

- **Autora:** Sara ([SaraMag25](https://github.com/SaraMag25))
- **Pergunta Motriz:** *Esse problema deveria realmente ser resolvido com inteligência artificial?*

## Documentos Principais

- **[Memorando Técnico Final](./MEMORANDO_TECNICO.md)** — Análise das funcionalidades, limitações de LLMs, prompts protótipos, critérios, tabela de casos de teste, riscos (LGPD), recomendação formal, proposta de piloto e reflexão final.
- **[Relatório de Execução](./RELATORIO_EXECUCAO.md)** — Evolução por marcos, decisões técnicas, falhas encontradas, uso de IA e verificação.

## Estrutura dos Arquivos e Construção Incremental

- **Nível Básico (`p1-basico`)** — *Concluído*
  - Compreensão e decomposição do problema: [docs/01_decomposicao_problema.md](./docs/01_decomposicao_problema.md)
  - Suíte de 15 casos de teste sintéticos: [dados/casos_teste.json](./dados/casos_teste.json)
- **Nível Intermediário (`p1-intermediario`)** — *Concluído*
  - Prompts versionados: [prompts/triagem_v1.txt](./prompts/triagem_v1.txt) e [prompts/triagem_v2.txt](./prompts/triagem_v2.txt)
  - Baseline determinístico e avaliador comparativo: [src/baseline_regras.py](./src/baseline_regras.py) e [src/avaliador_llm.py](./src/avaliador_llm.py)
  - Testes unitários automatizados: [tests/test_triagem.py](./tests/test_triagem.py)
  - Resultados reais e análise por critério: [resultados/comparacao_resultados.json](./resultados/comparacao_resultados.json) e [docs/02_prompts_e_criterios.md](./docs/02_prompts_e_criterios.md)
- **Nível Avançado (`p1-avancado`)** — *Concluído*
  - Consolidação de riscos, governança, piloto e recomendação final: [MEMORANDO_TECNICO.md](./MEMORANDO_TECNICO.md) e [RELATORIO_EXECUCAO.md](./RELATORIO_EXECUCAO.md)

## Ferramentas Utilizadas

- **Linguagem e Ambiente:** Python 3.12 (`venv`, `unittest` com `unittest.mock`)
- **Dependências ([requirements.txt](./requirements.txt)):** `google-genai==3.3.0` e `python-dotenv==1.2.4`
- **Modelo avaliado nos testes:** `gemini-3.5-flash-lite` (comparado contra `gemini-3.5-flash` e baseline determinístico em Python)

## Como Reproduzir os Testes Localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # preencha GEMINI_API_KEY e GEMINI_MODEL

# Testes unitários offline (6 testes com mock)
python -m unittest discover -s tests -v

# Execução comparativa completa na API Gemini
python src/avaliador_llm.py
```

## Vídeo de Apresentação

- **YouTube (Não listado):** https://youtu.be/X4r2kxs8iNE
