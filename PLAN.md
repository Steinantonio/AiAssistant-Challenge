# Plano de trabalho — AiAssistant-Challenge

## Objetivo

Entregar o protótipo do case até **terça-feira, 01/12/2026, 23:59** (horário de
Brasília), com meta interna de 20:00. Nada muda no repositório depois do prazo.

## Entregáveis obrigatórios

1. Repositório público no GitHub com histórico de commits de progresso real.
2. README com execução, decisões, limitações e uso de assistentes de código.
3. De 3 a 5 conversas de exemplo, ao menos uma não trivial.

## Decisões em vigor

- Python 3.12, Clean Architecture pequena, SDD + AI-DLC.
- CLI primeiro; API, UI e Render são extras.
- Um modelo com function calling; quatro tools; sem classificador prévio.
- Dados em memória (Bronze/Silver/Gold lógicos); manual por seção com BM25.
- Correções e dados sintéticos em `data/curated/`, sem editar os originais
  (`docs/data-treatment.md`).
- Persona "Mozart".
- Dependências podem ser baixadas do PyPI num `.venv`; cada uma será explicada em
  documento curto, para estudo de Python.
- Commits publicados com o e-mail pessoal.
- Fluxo `orquestrar`, tamanho G, com poucos subagentes: tasks pequenas feitas
  diretamente, revisão independente ao final.
- Falha do provedor sinaliza encaminhamento.
- Fontes, encaminhamento e guarda de valores no servidor.
- Provedor por API compatível com a da OpenAI; sem fallback automático.
- Ajustes da revisão aprovados em 29/11/2026 (`docs/ai/001-review.md`).

## Estado

- SPEC-001 v3 `approved` em 29/11/2026.
- Teste de tool calling feito (T-001-20): padrão `gemini-3.5-flash-lite`;
  alternativa `openai/gpt-oss-120b` no Groq.
- Nenhum código de aplicação, teste de aplicação ou avaliação executado.
- `.env` local criado e ignorado pelo Git.
- Repositório público em https://github.com/Steinantonio/AiAssistant-Challenge; enviar cada commit.

## Próximos passos

1. Executar o plano aprovado em `specs/001-customer-assistant/plan.md`.
2. Wave 1: estrutura, dependências com documento explicativo, dados tratados.
3. Waves 2 a 4 conforme `specs/001-customer-assistant/tasks.md`.
4. Wave 5 somente se sobrar tempo.

## Pendências e riscos

- Implementação inteira em cerca de dois dias.
- Cota gratuita pode limitar a avaliação (24 casos).
