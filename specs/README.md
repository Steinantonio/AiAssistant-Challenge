# Specs — Spec-Driven Development

Este diretório é a fonte de verdade do comportamento do produto. Código é
consequência de spec aprovada, não sua substituição.

## Fluxo

```text
brief → constitution → spec → contrato/plan → tasks
      → teste Red → implementação Green → avaliação → evidência → aprendizado
```

| Artefato | Responde | Local |
| --- | --- | --- |
| Brief | Por que existe? | `docs/00-brief.md` |
| Constitution | O que não pode ser violado? | `specs/constitution.md` |
| Spec | O que precisa fazer? | `specs/NNN-*/spec.md` |
| Plan | Como construir e provar? | `specs/NNN-*/plan.md` |
| Tasks | Qual o próximo passo pequeno? | `specs/NNN-*/tasks.md` |
| Contrato | Quais payloads e tools são estáveis? | `docs/contracts/` |
| Evidência | Como sabemos que funciona? | testes, `docs/evaluation.md`, `docs/ai/` |

## Ciclo de vida

- `draft`: em elaboração; não iniciar implementação.
- `approved`: critérios e contratos revisados; riscos e questões que afetam o
  comportamento foram aceitos.
- `implementing`: tasks de uma wave em progresso.
- `implemented`: todos os critérios têm testes ou evidências.
- `retired`: substituída, com link para a sucessora.

## Regras de escrita

- IDs estáveis `SPEC-NNN`, `AC-NNN-XX`, `PLAN-NNN`, `T-NNN-XX`; ID retirado não é
  reutilizado.
- Critérios em Given/When/Then, com resultado observável.
- Declarar escopo, não escopo, requisito de origem, contrato, prova, riscos e
  questões abertas.
- Mudança de comportamento começa na spec e atualiza contrato, tarefas e testes
  antes do código.
- Não aprovar spec sem delimitar o acesso a pedidos: dados reais exigem contexto
  confiável do servidor; o demo sintético é isolado e não é autenticação real.

## Specs atuais

| ID | Capacidade | Versão | Status |
| --- | --- | --- | --- |
| SPEC-001 | Assistente de atendimento ao cliente | 3 | Approved; obrigatórios implementados, AC-001-09 substituído pela SPEC-003 |
| SPEC-002 | Catálogo extensível por dados | 1 | Implemented |
| SPEC-003 | Interface web e publicação temporária | 1 | Implementing; falta a publicação (AC-003-09) |
