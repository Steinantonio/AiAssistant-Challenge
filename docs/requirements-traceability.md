# Rastreabilidade de requisitos

| ID | Requisito do case | Artefato/spec | Evidência | Estado |
| --- | --- | --- | --- | --- |
| R-01 | Python como linguagem principal | SPEC-001, PLAN-001 | `src/`, testes em `tests/` | atendido |
| R-02 | Persona e tom alinhados à loja | AC-001-01, 18 | E01, `examples/` | atendido; tom revisado manualmente |
| R-03 | Responder com o contexto fornecido | AC-001-02…05, 12, 14, 15, 20, 23 | Testes de tools e guardas; fontes nos exemplos | atendido |
| R-04 | Consultar dados e políticas conforme a intenção | AC-001-02…05, 13, 16, 17 | Tools por caso no relatório | atendido, com E17 falho |
| R-05 | Lidar com perguntas fora do escopo | AC-001-06 | E13, E14, E15; exemplo 05 | atendido |
| R-06 | Repositório Git público com progresso real | T-001-32 | Histórico de commits no GitHub | atendido |
| R-07 | README com execução, configuração e decisões | AC-001-10, 21 | Clone limpo instalou e passou nos testes | atendido |
| R-08 | Limitações e uso de assistentes de código | README, `docs/ai/` | Seções e registros 000–003 | atendido |
| R-09 | De 3 a 5 conversas de exemplo | AC-001-10 | 5 arquivos em `examples/` | atendido |
| R-10 | Ao menos uma conversa não trivial | AC-001-16 | Exemplo 02: pedido, política e prazo | atendido |
| R-11 | UI e deploy no Render (meta do projeto, extra) | SPEC-003 | `tests/web/`, verificação no navegador e na URL pública | atendido; demo temporária |
| R-12 | Catálogo extensível por dados (meta do projeto, extra) | SPEC-002 | `test_catalog_extension.py`, guia | atendido |

R-11 e R-12 não são exigências do PDF. Clean Architecture, Medallion, SDD/AI-DLC, guardas no
servidor e cliente de demonstração são escolhas de implementação.
