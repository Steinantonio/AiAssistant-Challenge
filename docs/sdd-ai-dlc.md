# SDD e AI-DLC neste repositório

## Princípio

O comportamento é descrito antes do código. Assistentes de IA podem apoiar cada
fase, mas cada saída precisa de artefato, responsável, validação e gate. O
repositório registra decisões e correções, não só o código final.

## Cadeia de artefatos

```text
PDF / brief
  → constitution
  → spec + contrato
  → plan por waves
  → tasks ordenadas
  → teste (Red)
  → implementação mínima (Green)
  → refactor
  → verificação + avaliação com modelo real
  → review + aprendizado
```

| Fase | Artefato | Gate |
| --- | --- | --- |
| Intenção | `docs/00-brief.md` | Escopo e fontes reconhecidos |
| Regras | `specs/constitution.md` | Limites de segurança e arquitetura definidos |
| Spec | `specs/NNN-*/spec.md` | Critérios Given/When/Then, testes e questões abertas tratadas |
| Contrato | `docs/contracts/agent-tools.md` (e `openapi.yaml` no extra) | Schemas revisados antes dos handlers/tools |
| Plano/tarefas | `specs/NNN-*/plan.md`, `tasks.md` | ordem, dependências e gates verificáveis |
| Red/Green | testes e código | teste falha pelo motivo correto e passa após a menor implementação |
| Evidência | `docs/ai/`, testes, `docs/evaluation.md` | comando e saída reais, sem alegações não verificadas |
| Aprendizado | change log/retrospectiva | correções e decisões rejeitadas registradas |

## Ciclo de mudança

1. Identificar requisito e spec aprovada.
2. Atualizar spec/contrato antes de alterar comportamento.
3. Criar tarefa pequena com critério de aceite e teste.
4. Implementar somente dentro da wave autorizada.
5. Rodar testes, linter, app e revisão; guardar a saída.
6. Atualizar rastreabilidade, tarefas, README e evidência de IA.

## Registro de IA

Para cada contribuição relevante, registrar em `docs/ai/NNN-topic.md`:

- modelo/ferramenta e objetivo do prompt (ou resumo fiel);
- arquivos e conteúdo gerados;
- verificação contra fontes de verdade e testes;
- correções realizadas e sugestões rejeitadas;
- riscos e próximos passos.

Não copiar modelo, chave ou cota de uma referência para produção sem verificar
disponibilidade atual. Não enviar segredos ou dados pessoais reais a um provedor
free sem decisão explícita.

## Status das specs

`draft` não autoriza implementação. `approved` exige critérios testáveis,
contratos sem ambiguidade material, escopo explícito e perguntas resolvidas ou
explicitamente aceitas. `implemented` exige evidência de todos os critérios.
