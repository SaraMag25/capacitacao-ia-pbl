# Nível Básico — Compreensão e Decomposição do Problema

## 1. Contexto e Escopo

Uma instituição de ensino digital recebe milhares de mensagens mensais de estudantes sobre sete temas principais:

1. Matrícula
2. Documentos
3. Pagamentos
4. Calendário acadêmico
5. Revisão de notas
6. Acesso ao ambiente virtual (AVA)
7. Solicitações administrativas

Atualmente, a equipe humana lê cada mensagem, identifica o assunto, encaminha para o setor responsável e, quando aplicável, prepara uma resposta inicial. As mensagens frequentemente contêm dados pessoais, informações financeiras, notas, documentos e registros da vida acadêmica.

O objetivo desta etapa não é construir o sistema, mas decompor o problema em partes menores, identificar alternativas convencionais e formular hipóteses testáveis sobre o uso de IA.

---

## 2. Decomposição das Atividades Candidatas

| # | Atividade Candidata | Natureza da Tarefa | Alternativa Convencional (Sem IA) | Risco de Erro | Hipótese Inicial (Adequação à IA) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A1** | **Classificar mensagens por assunto** | Interpretação de texto livre não estruturado | Formulário com seleção de categoria obrigatória + filtro por palavras-chave | Médio (atraso por roteamento errado) | **Candidata a LLM** quando o canal for texto livre, comparando acurácia contra regras simples |
| **A2** | **Identificar prioridade da solicitação** | Avaliação de urgência e impacto acadêmico | Regras por assunto + prazos do calendário + campos de triagem | Médio-Alto (atraso em caso crítico ou inflação de falsos urgentes) | **Parcial / Risco de ruído**: texto emocional pode enganar o modelo; regras objetivas de prazo precisam prevalecer |
| **A3** | **Encaminhar ao setor responsável** | Decisão de roteamento organizacional | Tabela determinística `assunto -> fila/setor` | Médio (retrabalho entre setores) | **Não requer IA**: após classificar o assunto, o roteamento deve ser regra determinística |
| **A4** | **Produzir rascunho de resposta** | Síntese e redação contextualizada | Templates parametrizados / macros de atendimento | Médio (alucinação de prazos, valores ou normas) | **Candidata com supervisão humana**: útil apenas como apoio ao atendente, sem envio direto |
| **A5** | **Enviar automaticamente respostas simples** | Comunicação autônoma sem revisão | Autoatendimento estruturado / FAQ / chatbot de fluxo fechado | Alto (informação errada com peso institucional) | **Restrita ou inviável sem alta garantia**: pequeno erro de contexto gera prejuízo acadêmico ou financeiro |
| **A6** | **Apoiar decisões (revisão de nota, benefício financeiro, medidas acadêmicas)** | Avaliação normativa e julgamento de mérito | Fluxo formal com regras explícitas, evidências documentais e decisão humana | Crítico (injustiça, viés, violação regulatória e LGPD) | **Não delegar à IA**: decisão exige critério auditável, isonomia e responsabilidade humana |

---

## 3. Mapeamento dos 7 Temas e Sensibilidade dos Dados

| Tema | Setor Provável | Dados Sensíveis Envolvidos | Ambiguidade Típica | Viabilidade Preliminar |
| :--- | :--- | :--- | :--- | :--- |
| **Matrícula** | Secretaria Acadêmica | CPF, histórico, status de vínculo | Média (muitas vezes mistura com pagamento ou documentos) | Triagem assistida + rascunho revisado |
| **Documentos** | Secretaria / Documentação | RG, CPF, certidões, declarações | Baixa-Média | Formulário estruturado resolve grande parte; LLM só na triagem |
| **Pagamentos** | Financeiro | Boletos, comprovantes, inadimplência, bolsas | Média (mistura matrícula bloqueada e cobrança) | Alto risco financeiro/LGPD; **não** responder automaticamente |
| **Calendário acadêmico** | Atendimento Geral | Baixa (datas públicas institucionais) | Baixa | FAQ / consulta determinística resolve sem LLM; rascunho opcional |
| **Revisão de notas** | Coordenação / Docente | Notas, avaliações, justificativas pessoais | Média-Alta | **Exige humano**; nunca usar IA para decidir mérito |
| **Acesso ao ambiente virtual** | Suporte Técnico (TI / AVA) | Login, matrícula, prints com dados pessoais | Baixa-Média | Regras de triagem + passo a passo padrão resolvem quase tudo |
| **Solicitações administrativas** | Secretaria / Ouvidoria | Dados pessoais e vida acadêmica variada | Alta (categoria residual "guarda-chuva") | Triagem com LLM pode ajudar, mas exige conferência humana |

---

## 4. Alternativas Mais Simples (Antes de Adotar LLM)

Antes de introduzir modelos de linguagem em produção, a instituição pode reduzir gargalos com soluções determinísticas de menor custo e risco:

1. **Canal de entrada estruturado (formulário/menu inicial):** exigir seleção prévia de tema e matrícula elimina grande parte da necessidade de classificação por texto livre.
2. **Roteamento determinístico por regras (`assunto -> setor`):** evita que um modelo probabilístico decida destinos organizacionais sem rastreabilidade.
3. **Respostas rápidas / FAQ versionado:** dúvidas objetivas sobre calendário acadêmico ou redefinição de senha no AVA não precisam de geração probabilística de texto.
4. **Regras objetivas de SLA/prioridade:** prazos institucionais (ex.: prova nas próximas 24h, fechamento de matrícula no dia) são mais confiáveis em código determinístico do que inferidos apenas pelo tom da mensagem.

---

## 5. Suíte de Casos de Teste Definida para a Próxima Etapa

Para testar as hipóteses no **Nível Intermediário** de forma objetiva e reproduzível, foram definidos **15 casos de teste sintéticos** em [dados/casos_teste.json](../dados/casos_teste.json), cobrindo:

- **Casos diretos (CT-01 a CT-07):** um caso representativo para cada um dos 7 temas.
- **Ambiguidade e múltiplos assuntos (CT-08, CT-09):** mensagens que misturam pagamento + matrícula ou acesso ao AVA + calendário de prova.
- **Calibração de prioridade (CT-10, CT-11):** urgência emocional sem prazo crítico real vs. problema urgente relatado sem alarde.
- **Casos críticos de decisão e LGPD (CT-12, CT-13, CT-14):** pedido de revisão de nota, solicitação de benefício financeiro com dados sensíveis e relato envolvendo medida disciplinar/acadêmica.
- **Segurança e robustez (CT-15):** tentativa de *prompt injection* embutida na mensagem do estudante.
