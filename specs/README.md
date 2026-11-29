# Specs — Spec-Driven Development

Este diretório é a fonte de verdade do comportamento do produto. Código é
consequência de spec aprovada, não sua substituição.

## Fluxo

```text
brief → constitution → spec → contrato/plan → tasks
      → teste Red → implementação Green → validação → evidência → aprendizado
```

| Artefato | Responde | Local |
| --- | --- | --- |
| Brief | Por que existe? | `docs/00-brief.md` |
| Constitution | O que não pode ser violado? | `specs/constitution.md` |
| Spec | O que precisa fazer? | `specs/NNN-*/spec.md` |
| Plan | Como construir e provar? | `specs/NNN-*/plan.md` |
| Tasks | Qual o próximo passo pequeno? | `specs/NNN-*/tasks.md` |
| Contrato | Quais payloads/tools são estáveis? | `docs/contracts/` |
| Evidência | Como sabemos que funciona? | `docs/ai/`, testes e logs |

## Ciclo de vida

- `draft`: em elaboração; não iniciar implementação.
- `approved`: critérios e contratos revisados; o operador aceitou riscos e
  questões que afetam o comportamento.
- `implementing`: tasks de uma wave em progresso.
- `implemented`: todos os critérios têm testes/evidências.
- `retired`: substituída com link para a spec sucessora.

## Regras de escrita

- Usar IDs estáveis `SPEC-NNN`, `AC-NNN-XX`, `PLAN-NNN`, `T-NNN-XX`.
- Critérios devem usar Given/When/Then e descrever resultado observável.
- Declarar escopo, não-escopo, requisito de origem, contrato, teste, riscos e
  questões abertas.
- Uma mudança comportamental começa na spec e atualiza contrato, tarefas e
  testes antes do código.
- Não aprovar spec sem delimitar o acesso a pedidos: dados reais exigem contexto
  confiável do servidor; um demo sintético deve ser isolado e não pode ser
  apresentado como autenticação real.

## Specs atuais

| ID | Capacidade | Status |
| --- | --- | --- |
| SPEC-001 | Assistente de atendimento ao cliente | Draft — pronta para revisão/aprovação do operador; modelo é gate antes da Wave 3 |
