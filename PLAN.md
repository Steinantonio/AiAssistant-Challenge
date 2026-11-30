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
- `.env` local criado e ignorado pelo Git.
- Repositório público em https://github.com/Steinantonio/AiAssistant-Challenge; enviar cada commit.

- Aplicação implementada (waves 1 a 4): CLI, 234 testes, ruff e import-linter
  passando.
- Avaliação no código final: 22 de 24, casos críticos aprovados.
- 5 conversas em `examples/`; clone limpo conferido.

- SPEC-002 implementada; SPEC-003 implementada, falta publicar.

## Próximos passos

1. Publicar a demo (`docs/deploy-render.md`) e testar a URL.
2. Pôr o link no README e enviar o e-mail antes de 01/12 às 23:59.
3. Sem aceite da web até 01/12 às 12:00, entregar sem o link.
4. Depois do prazo, não alterar o repositório; após a avaliação, derrubar o serviço
   e revogar a chave.

## Pendências e riscos

- Variação do modelo e cota do plano gratuito.
- Limite por visitante (30 por dia) depende da leitura correta do IP no Render.
