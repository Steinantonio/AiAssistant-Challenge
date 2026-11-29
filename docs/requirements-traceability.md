# Rastreabilidade de requisitos

| ID | Requisito do case | Artefato/spec | Evidência planejada |
| --- | --- | --- | --- |
| R-01 | Projeto com Python como linguagem principal | SPEC-001, PLAN-001 | teste de import/build e README |
| R-02 | Persona e tom alinhados à loja | SPEC-001 AC-001-01 | teste de resposta com critérios de tom |
| R-03 | Responder com o contexto fornecido | SPEC-001 AC-001-02…05, 12 | testes de tools/RAG e exemplos com fontes |
| R-04 | Consultar dados e políticas conforme intenção | contratos de tools; SPEC-001 AC-001-02…05, 11…13 | spy/fake ports em testes, rota selecionada e fontes na resposta |
| R-05 | Lidar com perguntas fora do escopo | SPEC-001 AC-001-06 | teste de redirecionamento |
| R-06 | Repositório Git público com progresso real | README / Wave 5 | publicação e histórico — responsabilidade do operador, fora desta etapa |
| R-07 | README explica execução, configuração e decisões | README / Wave 5 | checklist de release |
| R-08 | Limitações e uso de assistentes de código documentados | README, `docs/ai/` | revisão da narrativa e evidências |
| R-09 | De 3 a 5 conversas de exemplo | Wave 5 | diretório de examples, quantidade e cenários conferidos |
| R-10 | Pelo menos uma conversa não trivial com consulta a dados ou política | Wave 5 | transcrição que cite tool e fonte real do fixture |
| R-11 | UI/deploy no Render propostos pelo operador | SPEC-001 AC-001-09 | smoke test de URL, health check, captura da UI |

R-11 é uma meta de solução acordada com o operador, não uma exigência do PDF.
Requisitos só passam a “done” com spec, teste/verificação e evidência capturada.
Pseudo-MCP, Medallion, RAG reutilizável, triagem operacional e lookup sintético
com contexto de servidor são escolhas de implementação que complementam o case;
não são requisitos explícitos do PDF.
