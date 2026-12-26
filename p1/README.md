# P1 — Análise de Viabilidade para Atendimento com IA

Análise técnica para avaliar se, onde, como e sob quais condições a inteligência artificial (LLMs) deve — ou não deve — ser utilizada no atendimento estudantil de uma instituição de ensino digital.

## Pergunta Motriz

> Esse problema deveria realmente ser resolvido com inteligência artificial?

## Documento Principal

- **[Memorando Técnico Final](./MEMORANDO_TECNICO.md)** — Recomendação fundamentada nas evidências dos testes, riscos (LGPD), governança e limites da análise.
- **[Relatório de Execução](./RELATORIO_EXECUCAO.md)** — Evolução por marcos, decisões técnicas, falhas encontradas e verificação.

## Estrutura Incremental do Projeto

- **Nível Básico (`p1-basico`)** — *Concluído*
  - Compreensão e decomposição do problema: [docs/01_decomposicao_problema.md](./docs/01_decomposicao_problema.md)
  - Suíte de 15 casos de teste sintéticos: [dados/casos_teste.json](./dados/casos_teste.json)
- **Nível Intermediário (`p1-intermediario`)** — *Concluído*
  - Prompts versionados: [prompts/triagem_v1.txt](./prompts/triagem_v1.txt) e [prompts/triagem_v2.txt](./prompts/triagem_v2.txt)
  - Baseline determinístico e avaliador comparativo: [src/baseline_regras.py](./src/baseline_regras.py) e [src/avaliador_llm.py](./src/avaliador_llm.py)
  - Testes unitários automatizados: [tests/test_triagem.py](./tests/test_triagem.py)
  - Resultados reais e análise por critério: [resultados/comparacao_resultados.json](./resultados/comparacao_resultados.json) e [docs/02_prompts_e_criterios.md](./docs/02_prompts_e_criterios.md)
- **Nível Avançado (`p1-avancado`)** — *Concluído*
  - Consolidação de riscos, governança e recomendação final: [MEMORANDO_TECNICO.md](./MEMORANDO_TECNICO.md) e [RELATORIO_EXECUCAO.md](./RELATORIO_EXECUCAO.md)

## Como Executar os Testes Localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

python -m unittest discover -s tests -v
python src/avaliador_llm.py
```

## Link para o Vídeo

*(A incluir após gravação e publicação.)*
