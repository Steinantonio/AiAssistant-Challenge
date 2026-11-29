# Rastreabilidade de requisitos

| ID | Requisito do case | Artefato/spec | Evidência planejada |
| --- | --- | --- | --- |
| R-01 | Python como linguagem principal | SPEC-001, PLAN-001 | Testes e README |
| R-02 | Persona e tom alinhados à loja | AC-001-01, 18; `prompt-strategy.md` | E01 e revisão manual de tom |
| R-03 | Responder com o contexto fornecido | AC-001-02…05, 12, 14, 15, 20 | Testes de tools e guardas; exemplos com fontes |
| R-04 | Consultar dados e políticas conforme a intenção | Contratos de tools; AC-001-02…05, 13, 16, 17 | Tools chamadas por caso na avaliação |
| R-05 | Lidar com perguntas fora do escopo | AC-001-06 | E13, E14, E15 |
| R-06 | Repositório Git público com progresso real | PLAN-001, T-001-32 | Histórico de commits e URL |
| R-07 | README com execução, configuração e decisões | AC-001-10, 21 | Clone limpo segue o README |
| R-08 | Limitações e uso de assistentes de código | README, `docs/ai/` | Revisão |
| R-09 | De 3 a 5 conversas de exemplo | AC-001-10, T-001-30 | `examples/` |
| R-10 | Ao menos uma conversa não trivial | AC-001-16 | Transcrição de devolução com pedido e política |
| R-11 | UI e deploy no Render (meta do projeto, extra) | AC-001-09, Wave 5 | URL e smoke test, se executado |

R-11 não é exigência do PDF e não bloqueia a entrega. Clean Architecture,
Medallion, SDD/AI-DLC, guardas no servidor e cliente de demonstração são escolhas
de implementação, não requisitos explícitos.

Um requisito só passa a concluído com spec, teste ou verificação e evidência.
**Estado em 29/11/2026:** nenhum requisito de execução concluído.
