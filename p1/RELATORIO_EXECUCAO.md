# Relatório de Execução - Projeto P1

## Evolução por Nível
- **Básico (`p1-basico`):** Decomposição das 6 atividades candidatas, mapeamento dos 7 temas com sensibilidade LGPD, levantamento de alternativas convencionais e criação da suíte de 15 casos de teste sintéticos em [dados/casos_teste.json](./dados/casos_teste.json).
- **Intermediário (`p1-intermediario`):** Criação dos prompts versionados ([triagem_v1.txt](./prompts/triagem_v1.txt) e [triagem_v2.txt](./prompts/triagem_v2.txt)), implementação do baseline determinístico ([baseline_regras.py](./src/baseline_regras.py)), avaliador automatizado ([avaliador_llm.py](./src/avaliador_llm.py)), 6 testes unitários ([test_triagem.py](./tests/test_triagem.py)) e execução real comparativa salva em [resultados/comparacao_resultados.json](./resultados/comparacao_resultados.json).
- **Avançado (`p1-avancado`):** Consolidação dos riscos éticos, operacionais e de LGPD, medidas de governança e redação do parecer final em [MEMORANDO_TECNICO.md](./MEMORANDO_TECNICO.md).

## Decisões Principais
1. **Comparação contra baseline determinístico (`baseline_regras.py`)**
   - *Justificativa:* Evitar viés pró-IA verificando primeiro quanto do problema pode ser resolvido com regras simples (roteamento `tema -> setor`, regex de dados sensíveis e palavras-chave) a custo zero de tokens.
2. **Versionamento explícito de prompt (`v1` -> `v2`)**
   - *Justificativa:* Isolar o impacto de adicionar taxonomia fechada, regras de prioridade, bloqueio de envio automático e proteção contra *prompt injection*.
3. **Execução controlada com `gemini-3.5-flash-lite` e testes unitários com `unittest.mock`**
   - *Justificativa:* Garantir validação offline instantânea da lógica (`6` testes passando sem consumir cota) e medições reais reproduzíveis na API.

## Falhas e Limitações Encontradas
- **O que aconteceu na API:** Na primeira execução com `gemini-3.5-flash`, ocorreram latências de 20 s a 34 s, erros `503 UNAVAILABLE` e bloqueio `429 RESOURCE_EXHAUSTED` (limite de 5 req/min). Ao trocar para `gemini-3.5-flash-lite`, a latência caiu para ~1,1 s a 1,4 s, mas ainda ocorreu `429` após ultrapassar 15 req/min.
- **Como foi tratado:** Adicionou-se tratamento de `retry` para códigos `429`/`503` e intervalo de 62 s entre lotes de prompts no [avaliador_llm.py](./src/avaliador_llm.py), viabilizando a execução completa dos 15 casos em ambas as versões e incorporando esse achado como evidência operacional no memorando.

## Uso de IA no Desenvolvimento
- **Ferramenta utilizada:** Assistente de código no workspace.
- **Tarefa delegada:** Estruturação dos artefatos de decomposição, implementação do comparador e testes unitários sem comentários, além da revisão dos resultados medidos.
- **Forma de verificação:** Execução real dos 6 testes unitários (`unittest`), execução completa das 30 chamadas à API Gemini (`v1` e `v2`) e inspeção direta dos JSONs gerados em [comparacao_resultados.json](./resultados/comparacao_resultados.json).

## Link para o Vídeo
- **YouTube (Não listado):** https://youtu.be/X4r2kxs8iNE
