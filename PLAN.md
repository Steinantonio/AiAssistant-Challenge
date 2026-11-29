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
- Fontes, encaminhamento e guarda de valores no servidor.
- Provedor por API compatível com a da OpenAI; sem fallback automático.
- Ajustes da revisão aprovados em 29/11/2026 (`docs/ai/001-review.md`).

## Estado

- Documentação v2 pronta; SPEC-001 em `draft`, aguardando aprovação.
- Teste de tool calling feito (T-001-20): padrão proposto
  `gemini-3.5-flash-lite`; alternativa `openai/gpt-oss-120b` no Groq.
- Nenhum código de aplicação, teste de aplicação ou avaliação executado.
- Autorizados: criar o repositório público e usar chaves de LLM já existentes na
  máquina; `.env` local criado e ignorado pelo Git.

## Próximos passos

1. Definir o e-mail dos commits e publicar o repositório (T-001-32).
2. Aprovar a SPEC-001 v2 (T-001-04).
3. Waves 1 a 4 conforme `specs/001-customer-assistant/tasks.md`.
4. Wave 5 somente se sobrar tempo.

## Pendências e riscos

- Instalar dependências do PyPI na Wave 1.
- Cota gratuita pode limitar a avaliação.
- Escolhas reversíveis a revisar: sem SQLite, persona "Clave", limite de 5
  chamadas, `coming_soon` como "em breve", cliente demo padrão 2.
