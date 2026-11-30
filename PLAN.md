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
- Dependências baixadas do PyPI num `.venv`; cada uma é explicada em
  `docs/dependencies.md`.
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
- `.env` local criado e ignorado pelo Git.
- Repositório público em https://github.com/Steinantonio/AiAssistant-Challenge; enviar cada commit.

- Aplicação implementada: CLI e web, 283 testes, ruff e import-linter passando.
- Avaliação após a SPEC-002: 23 de 24, casos críticos aprovados.
- 5 conversas em `examples/`.
- SPEC-002 implementada; SPEC-003 publicada em
  https://emporio-assistente-demo.onrender.com/ e conferida em 30/11
  (`docs/ai/003-implementation-log.md`).

## Próximos passos

1. Testar o limite pelo celular, em outra rede (`docs/deploy-render.md`).
2. Pôr o link da demo no README e concluir a SPEC-003.
3. Enviar o e-mail antes de 01/12 às 18:00.
4. Sem o teste do celular até 01/12 às 12:00, entregar sem o link no README.
5. Depois do prazo, não alterar o repositório; após a avaliação, derrubar o serviço
   e revogar a chave.

## Pendências e riscos

- Variação do modelo e cota do plano gratuito.
- Falta confirmar que visitantes de redes diferentes são contados separadamente.
