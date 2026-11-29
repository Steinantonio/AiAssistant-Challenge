# Tasks — SPEC-001

Status inicial: **nenhuma implementação autorizada**. As tasks abaixo são
planejadas e só começam quando SPEC-001 estiver aprovada.

| ID | Wave | Task | Dependência | Prova de conclusão | Estado |
| --- | --- | --- | --- | --- | --- |
| T-001-01 | 0 | Registrar escopo sintético e contexto fixo de pedido criado no servidor | nenhuma | AC-001-05 e limites demo documentados | concluída |
| T-001-02 | 0 | Registrar UI, histórico, rate limit e interpretação conservadora do manual; manter modelo como pendência | nenhuma | decisões e questão do modelo explícitas na spec | concluída |
| T-001-03 | 0 | Revisar OpenAPI e schemas de tools | T-001-01, T-001-02 | contrato consistente; exemplos válidos/inválidos; parse/validação registrados em `docs/ai/000-spec-discovery.md` | concluída |
| T-001-04 | 0 | Revisar e aprovar SPEC-001 com o operador | T-001-03 | aprovação explícita; status `approved`; ACs testáveis | bloqueada |
| T-001-05 | 1 | Criar testes de ingestão Bronze/Silver e relatório de qualidade | T-001-04 | CSV/PDF e anomalias conhecidas cobertos por fixtures | planned |
| T-001-06 | 1 | Implementar importação para tabelas Bronze, normalização Silver e read models SQLite | T-001-05 | testes de tipos, IDs, FKs, preços e anomalias passam | planned |
| T-001-07 | 2 | Construir o índice local de conhecimento reutilizável com fontes/citações | T-001-06 | perguntas de política recuperam trecho, seção, página e versão sem reler PDF por mensagem | planned |
| T-001-08 | 2 | Implementar registry/dispatcher pseudo-MCP e tools allowlisted | T-001-06, T-001-07 | schemas, filtros, contexto demo e propriedade do pedido cobertos por unit tests | planned |
| T-001-09 | 3 | Testar contrato HTTP via OpenAPI | T-001-04 | integração da API corresponde aos exemplos de contrato | planned |
| T-001-10 | 3 | Implementar provider port, triagem de atendimento e orquestração limitada | T-001-08, T-001-09 | provider fake prova rotas, tools, limites e falhas; sem score de cliente | planned |
| T-001-11 | 3 | Selecionar e avaliar modelo real em PT-BR/tool calling | T-001-10 | relatório de qualidade, latência e cota atual; sem fallback silencioso | planned |
| T-001-12 | 4 | Implementar UI leve e estados acessíveis | T-001-09, T-001-10 | testes de estados/teclado e revisão mobile | planned |
| T-001-13 | 4 | Containerizar e configurar Render/health check | T-001-11, T-001-12 | deploy real, smoke test e health check documentados | planned |
| T-001-14 | 5 | Produzir 3–5 exemplos de conversa com fontes verificadas | T-001-13 | cenários variados, incluindo tool tabular, RAG, pedido demo e encaminhamento | planned |
| T-001-15 | 5 | Fechar README, traceability, evidências de IA e revisão | T-001-14 | checklist local completo; publicação fica a cargo do operador | planned |

## Mapa planejado de verificação dos critérios

Os nomes abaixo são alvos planejados, não testes já implementados/executados.

| Critério | Verificação planejada |
| --- | --- |
| AC-001-01 | `test_persona_uses_pt_br_and_store_tone` |
| AC-001-02 | `test_product_search_applies_category_price_and_stock_filters` |
| AC-001-03 | `test_product_price_comes_from_catalog_tool` |
| AC-001-04 | `test_online_return_answer_cites_policy_source` |
| AC-001-05 | `test_demo_order_lookup_checks_server_context_ownership` |
| AC-001-06 | `test_out_of_scope_accessory_is_redirected_without_invented_partner` |
| AC-001-07 | `test_policy_differences_are_cited_and_case_application_handed_off` |
| AC-001-08 | `test_provider_failure_returns_safe_controlled_response` |
| AC-001-09 | `verify_demo_ui_accessibility_rate_limit_and_healthcheck` (integração + smoke manual) |
| AC-001-10 | `verify_examples_readme_and_release_evidence` (checklist manual) |
| AC-001-11 | `test_triage_routes_request_without_customer_scoring` |
| AC-001-12 | `test_knowledge_index_is_reused_and_returns_source_metadata` |
| AC-001-13 | `test_tool_dispatcher_rejects_unknown_tools_and_invalid_arguments` |

Qualquer mudança de comportamento fora desses itens exige alteração aprovada da
spec antes de implementação.
